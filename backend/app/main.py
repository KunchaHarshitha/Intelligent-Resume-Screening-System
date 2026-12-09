import csv, hashlib, io, os, re, uuid
from pathlib import Path
from fastapi import FastAPI, Depends, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from .database import Base, engine, get_db
from .models import User, Job, Resume, ScreeningResult, AuditLog
from .schemas import RegisterIn, LoginIn, JobIn
from .security import hash_password, verify_password, token_for, current_user
from ai_engine.resume_parser import extract_text, parse_resume
from ai_engine.scoring_engine import score_resume, experience_component

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Intelligent Resume Screening API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=[os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", "./private_uploads")).resolve()
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
MAX_BYTES = 5 * 1024 * 1024
ALLOWED_TYPES = {"application/pdf", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"}

def audit(db, user, action, detail=""):
    db.add(AuditLog(actor_id=user.id, action=action, detail=detail[:500]))

def job_dict(j):
    return {"id":j.id,"title":j.title,"description":j.description,"required_skills":j.required_skills,"preferred_skills":j.preferred_skills,"experience_years":j.experience_years,"education":j.education,"certifications":j.certifications,"location":j.location,"employment_type":j.employment_type,"created_at":j.created_at.isoformat()}

def result_dict(r, result):
    return {"id":r.id,"candidate_name":r.candidate_name,"email":r.email,"phone":r.phone,"skills":r.skills,"experience_years":r.experience_years,"education_text":r.education_text,"original_name":r.original_name,"uploaded_at":r.uploaded_at.isoformat(),"score":result.score,"skill_score":result.skill_score,"semantic_score":result.semantic_score,"experience_score":result.experience_score,"education_score":result.education_score,"matched_skills":result.matched_skills,"missing_skills":result.missing_skills,"explanation":result.explanation}

@app.get("/api/health")
def health(): return {"status":"ok"}

@app.post("/api/auth/register")
def register(data: RegisterIn, db: Session = Depends(get_db)):
    email=data.email.lower()
    if db.query(User).filter_by(email=email).first(): raise HTTPException(409,"Email is already registered")
    user=User(email=email,full_name=data.full_name.strip(),password_hash=hash_password(data.password))
    db.add(user); db.commit(); db.refresh(user)
    return {"access_token":token_for(user),"token_type":"bearer","user":{"id":user.id,"email":user.email,"full_name":user.full_name,"role":user.role}}

@app.post("/api/auth/login")
def login(data: LoginIn, db: Session = Depends(get_db)):
    user=db.query(User).filter_by(email=data.email.lower()).first()
    if not user or not verify_password(data.password,user.password_hash): raise HTTPException(401,"Incorrect email or password")
    return {"access_token":token_for(user),"token_type":"bearer","user":{"id":user.id,"email":user.email,"full_name":user.full_name,"role":user.role}}

@app.get("/api/auth/me")
def me(user: User = Depends(current_user)):
    return {"id":user.id,"email":user.email,"full_name":user.full_name,"role":user.role}

@app.get("/api/jobs")
def jobs(db: Session = Depends(get_db), user: User = Depends(current_user)):
    return [job_dict(x) for x in db.query(Job).filter_by(owner_id=user.id).order_by(Job.created_at.desc()).all()]

@app.post("/api/jobs")
def create_job(data: JobIn, db: Session = Depends(get_db), user: User = Depends(current_user)):
    if data.employment_type not in {"Full-time","Part-time","Internship"}: raise HTTPException(422,"Invalid employment type")
    j=Job(owner_id=user.id,**data.model_dump()); db.add(j); audit(db,user,"job.created",j.title); db.commit(); db.refresh(j); return job_dict(j)

@app.put("/api/jobs/{job_id}")
def update_job(job_id: int, data: JobIn, db: Session = Depends(get_db), user: User = Depends(current_user)):
    j=db.query(Job).filter_by(id=job_id,owner_id=user.id).first()
    if not j: raise HTTPException(404,"Job not found")
    for k,v in data.model_dump().items(): setattr(j,k,v)
    audit(db,user,"job.updated",j.title); db.commit(); db.refresh(j); return job_dict(j)

@app.delete("/api/jobs/{job_id}")
def delete_job(job_id: int, db: Session = Depends(get_db), user: User = Depends(current_user)):
    j=db.query(Job).filter_by(id=job_id,owner_id=user.id).first()
    if not j: raise HTTPException(404,"Job not found")
    for r in db.query(Resume).filter_by(job_id=j.id,owner_id=user.id).all():
        (UPLOAD_DIR/r.stored_name).unlink(missing_ok=True); db.delete(r)
    db.delete(j); audit(db,user,"job.deleted",j.title); db.commit(); return {"deleted":True}

@app.post("/api/jobs/{job_id}/resumes")
async def upload_resumes(job_id: int, files: list[UploadFile] = File(...), db: Session = Depends(get_db), user: User = Depends(current_user)):
    job=db.query(Job).filter_by(id=job_id,owner_id=user.id).first()
    if not job: raise HTTPException(404,"Job not found")
    if len(files)>20: raise HTTPException(400,"Upload at most 20 resumes at a time")
    output=[]
    for f in files:
        name=Path(f.filename or "").name
        suffix=Path(name).suffix.lower()
        if len(name)>100 or suffix not in {".pdf",".docx"}: output.append({"filename":name[:100],"error":"Filename must be at most 100 characters; use PDF or DOCX"}); continue
        stored=uuid.uuid4().hex+suffix; dest=UPLOAD_DIR/stored
        try:
            digest=hashlib.sha256(); size=0
            with dest.open("wb") as out:
                while chunk:=await f.read(1024*1024):
                    size+=len(chunk)
                    if size>MAX_BYTES: raise ValueError("File exceeds 5 MB")
                    digest.update(chunk); out.write(chunk)
            if size<10*1024: raise ValueError("File must be at least 10 KB")
            with dest.open("rb") as stream: head=stream.read(8)
            if suffix==".pdf" and not head.startswith(b"%PDF-"): raise ValueError("File content is not a valid PDF")
            if suffix==".docx" and not head.startswith(b"PK"): raise ValueError("File content is not a valid DOCX")
            sha=digest.hexdigest()
            if db.query(Resume).filter_by(owner_id=user.id,job_id=job.id,sha256=sha).first(): raise ValueError("Duplicate resume already uploaded for this job")
            text,_=extract_text(str(dest)); parsed=parse_resume(text)
            d={"required_skills":job.required_skills,"preferred_skills":job.preferred_skills,"description":job.description,"experience_years":job.experience_years,"education":job.education}
            score=score_resume(text,parsed["skills"],d)
            score["experience_score"]=round(experience_component(parsed["experience_years"],job.experience_years),1)
            score["score"]=round(.4*score["skill_score"]+.3*score["semantic_score"]+.2*score["experience_score"]+.1*score["education_score"],1)
            explanation=f"Required skills: {len(score['matched_skills'])}/{len(job.required_skills)} matched. Text similarity: {score['semantic_score']:.1f}%. Experience evidence: {parsed['experience_years']:g} of {job.experience_years} requested years. Education requirement: {'matched' if score['education_score']==100 else 'not detected'}; review evidence manually."
            resume=Resume(owner_id=user.id,job_id=job.id,original_name=name,stored_name=stored,sha256=sha,candidate_name=parsed["name"],email=parsed["email"],phone=parsed["phone"],skills=parsed["skills"],experience_years=parsed["experience_years"],education_text=parsed["education_text"],extracted_text=text)
            db.add(resume); db.flush()
            res=ScreeningResult(resume_id=resume.id,job_id=job.id,score=score["score"],skill_score=score["skill_score"],semantic_score=score["semantic_score"],experience_score=score["experience_score"],education_score=score["education_score"],matched_skills=score["matched_skills"],missing_skills=score["missing_skills"],explanation=explanation)
            db.add(res); db.commit(); output.append({"filename":name,"candidate_name":resume.candidate_name,"score":res.score,"status":"processed"})
        except Exception as e:
            db.rollback(); dest.unlink(missing_ok=True)
            message=str(e) if isinstance(e,(ValueError,)) else "Could not read this document; verify it is a valid, unencrypted PDF or DOCX"
            output.append({"filename":name,"error":message})
        finally: await f.close()
    audit(db,user,"resume.batch_uploaded",f"job_id={job.id}; count={len(output)}"); db.commit()
    return {"results":output}

@app.get("/api/jobs/{job_id}/candidates")
def candidates(job_id:int, search:str="", min_score:float=0, db:Session=Depends(get_db), user:User=Depends(current_user)):
    if not db.query(Job).filter_by(id=job_id,owner_id=user.id).first(): raise HTTPException(404,"Job not found")
    rows=db.query(Resume,ScreeningResult).join(ScreeningResult,ScreeningResult.resume_id==Resume.id).filter(Resume.job_id==job_id,Resume.owner_id==user.id,ScreeningResult.job_id==job_id,ScreeningResult.score>=min_score).all()
    rows=[result_dict(r,s) for r,s in rows]
    if search:
        q=search.casefold(); rows=[x for x in rows if q in (x["candidate_name"]+" "+x["email"]+" "+" ".join(x["skills"])).casefold()]
    return sorted(rows,key=lambda x:(-x["score"],x["candidate_name"].casefold()))

@app.get("/api/candidates/{candidate_id}")
def candidate(candidate_id:int, db:Session=Depends(get_db), user:User=Depends(current_user)):
    r=db.query(Resume).filter_by(id=candidate_id,owner_id=user.id).first()
    if not r: raise HTTPException(404,"Candidate not found")
    s=db.query(ScreeningResult).filter_by(resume_id=r.id).order_by(ScreeningResult.created_at.desc()).first()
    data=result_dict(r,s) if s else {"id":r.id,"candidate_name":r.candidate_name}
    data["extracted_text"]=r.extracted_text
    return data

@app.get("/api/dashboard")
def dashboard(db:Session=Depends(get_db),user:User=Depends(current_user)):
    jobs=db.query(Job).filter_by(owner_id=user.id).all(); resumes=db.query(Resume).filter_by(owner_id=user.id).all()
    results=db.query(ScreeningResult).join(Resume).filter(Resume.owner_id==user.id).all()
    return {"jobs":len(jobs),"resumes":len(resumes),"screenings":len(results),"average_score":round(sum(x.score for x in results)/len(results),1) if results else 0,"recent_candidates":[result_dict(r,s) for r,s in db.query(Resume,ScreeningResult).join(ScreeningResult).filter(Resume.owner_id==user.id).order_by(Resume.uploaded_at.desc()).limit(5).all()]}

@app.get("/api/jobs/{job_id}/export.csv")
def export_csv(job_id:int,db:Session=Depends(get_db),user:User=Depends(current_user)):
    rows=candidates(job_id,db=db,user=user)
    buf=io.StringIO(); w=csv.writer(buf); w.writerow(["Rank","Candidate","Email","Score","Skills matched","Missing skills","Experience years","Resume"])
    for i,x in enumerate(rows,1): w.writerow([i,x["candidate_name"],x["email"],x["score"],", ".join(x["matched_skills"]),", ".join(x["missing_skills"]),x["experience_years"],x["original_name"]])
    return StreamingResponse(iter([buf.getvalue()]),media_type="text/csv",headers={"Content-Disposition":f"attachment; filename=job-{job_id}-screening.csv"})

@app.get("/api/jobs/{job_id}/export.pdf")
def export_pdf(job_id:int,db:Session=Depends(get_db),user:User=Depends(current_user)):
    rows=candidates(job_id,db=db,user=user); job=db.query(Job).filter_by(id=job_id,owner_id=user.id).first()
    if not job: raise HTTPException(404,"Job not found")
    buf=io.BytesIO(); c=canvas.Canvas(buf,pagesize=letter); width,height=letter; y=height-50
    c.setFont("Helvetica-Bold",16); c.drawString(45,y,"Screening report: "+job.title[:60]); y-=28
    c.setFont("Helvetica",9); c.drawString(45,y,"Ranked job-related evidence. Scores support recruiter review and are not hiring decisions."); y-=24
    for i,x in enumerate(rows,1):
        if y<90: c.showPage(); y=height-50; c.setFont("Helvetica",9)
        for line in [f"{i}. {x['candidate_name']} — {x['score']}%",f"Matched: {', '.join(x['matched_skills']) or 'None'}",f"Missing: {', '.join(x['missing_skills']) or 'None'}",f"{x['explanation'][:130]}"]:
            c.drawString(45,y,line[:110]); y-=13
        y-=8
    c.save(); buf.seek(0)
    return StreamingResponse(buf,media_type="application/pdf",headers={"Content-Disposition":f"attachment; filename=job-{job_id}-screening.pdf"})
