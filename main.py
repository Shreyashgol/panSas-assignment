from fastapi import Depends, FastAPI, HTTPException, Response, status
from sqlalchemy.orm import Session
import models, schemas, crud
from database import engine, get_db

models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Candidate Tracking API",
    version="1.0.0",
    description="Sample FastAPI CRUD project backed by SQLAlchemy and PostgreSQL.",
)


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok"}


@app.post(
    "/candidates/",
    response_model=schemas.CandidateResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Candidates"],
)
def create_candidate(candidate: schemas.CandidateCreate, db: Session = Depends(get_db)):
    existing = crud.get_candidate_by_email(db, candidate.email)
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    return crud.create_candidate(db=db, candidate=candidate)


@app.get("/candidates/", response_model=list[schemas.CandidateResponse], tags=["Candidates"])
def read_candidates(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_candidates(db, skip=skip, limit=limit)


@app.get("/candidates/{candidate_id}", response_model=schemas.CandidateResponse, tags=["Candidates"])
def read_candidate(candidate_id: int, db: Session = Depends(get_db)):
    db_candidate = crud.get_candidate(db, candidate_id=candidate_id)
    if db_candidate is None:
        raise HTTPException(status_code=404, detail="Candidate not found")
    return db_candidate


@app.put("/candidates/{candidate_id}", response_model=schemas.CandidateResponse, tags=["Candidates"])
def update_candidate(
    candidate_id: int,
    candidate: schemas.CandidateUpdate,
    db: Session = Depends(get_db),
):
    db_candidate = crud.get_candidate(db, candidate_id=candidate_id)
    if db_candidate is None:
        raise HTTPException(status_code=404, detail="Candidate not found")

    if candidate.email and candidate.email != db_candidate.email:
        existing = crud.get_candidate_by_email(db, candidate.email)
        if existing:
            raise HTTPException(status_code=400, detail="Email already registered")

    return crud.update_candidate(db=db, db_candidate=db_candidate, candidate=candidate)


@app.delete("/candidates/{candidate_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Candidates"])
def delete_candidate(candidate_id: int, db: Session = Depends(get_db)):
    db_candidate = crud.delete_candidate(db, candidate_id=candidate_id)
    if db_candidate is None:
        raise HTTPException(status_code=404, detail="Candidate not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
