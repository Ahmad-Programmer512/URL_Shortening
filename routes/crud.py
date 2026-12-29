from fastapi import FastAPI, Depends, APIRouter, HTTPException, status
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from datetime import datetime
from pydantic import BaseModel, HttpUrl
from database import Base, engine, get_db
import secrets, string
import models

router = APIRouter()

@router.post("/shorten", status_code=201)
def get_short_url(data: str, db: Session = Depends(get_db)):
    characters = string.ascii_letters + string.digits

    short_code  = ''.join(
        secrets.choice(characters)
        for _ in range(4)
    )

    new_url = models.URLS(
        url=str(data),
        short_code=short_code
    )

    db.add(new_url)
    db.commit()
    db.refresh(new_url)
    

    return {
        "id": str(new_url.id),
        "url": new_url.url,
        "shortCode": new_url.short_code,
        "createdAt": new_url.created_at,
        "updatedAt": new_url.updated_at,
        "access_count": new_url.access_count
    }

@router.get("/original_url")
def get_original_url(short_code: str, db: Session = Depends(get_db)):
    url_record = db.query(models.URLS).filter(
        models.URLS.short_code == short_code
    ).first()

    if url_record is None:
        raise HTTPException(404, "Short URL not found")

    url_record.access_count += 1
    db.commit()

    return {
        "id":  url_record.id,
        "url": url_record.url,
        "shortCode": url_record.short_code,
        "createdAt": url_record.created_at,
        "updatedAt": url_record.updated_at,
        "access_count": url_record.access_count
    }

@router.get("/{short_code}")
def open_url(short_code: str, db: Session = Depends(get_db)):

    url_record = db.query(models.URLS).filter(
        models.URLS.short_code == short_code
    ).first()

    print("Matched record:", url_record)

    if url_record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Short URL not found"
        )

    return RedirectResponse(
        url=url_record.url,
        status_code=307
    )

@router.put("/update_url")
def update_url(url: str, new_url: str, db: Session = Depends(get_db)):
    url_record = db.query(models.URLS).filter(
        models.URLS.url == url
    ).first()


    if url_record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="URL not found"
        )

    url_record.url = new_url
    url_record.updated_at = datetime.utcnow()

    db.commit()
    db.refresh(url_record)

    return {
        "id":  url_record.id,
        "url": url_record.url,
        "shortCode": url_record.short_code,
        "createdAt": url_record.created_at,
        "updatedAt": url_record.updated_at,
        "access_count": url_record.access_count
    }

@router.delete("/delete_url", status_code=status.HTTP_200_OK)
def delete_url(short_code: str, db: Session = Depends(get_db)):
    url_record = db.query(models.URLS).filter(
        models.URLS.short_code == short_code
    ).first()


    if url_record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Short URL not found"
        )

    db.delete(url_record)
    db.commit()

    return {"message": "Deleted successfully"}