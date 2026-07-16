from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.responses import JSONResponse

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from database import get_db
from schemas import (
    ClinicCreate,
    ClinicResponse,
    ClinicDetailResponse,
    DoctorCreate,
    DoctorResponse,
    DoctorUpdate
)

from service import (
    create_clinic,
    get_clinic_by_id,
    get_all_clinics,
    create_doctor,
    get_doctor_by_id,
    get_doctors_by_clinic,
    update_doctor,
    delete_license
)

app = FastAPI()


# Global Exception Handler

@app.exception_handler(IntegrityError)
def integrity_error_handler(exc):
    return JSONResponse(
        status_code=400,
        content={
            "detail": str(exc.orig)
        }
    )



@app.post(
    "/clinics",
    response_model=ClinicResponse,
    status_code=201
)
def create_new_clinic(
    clinic: ClinicCreate,
    db: Session = Depends(get_db)
):
    return create_clinic(db, clinic)


@app.get(
    "/clinics",
    status_code=200
)
def get_clinics(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1),
    search: str = "",
    db: Session = Depends(get_db)
):
    return get_all_clinics(
        db=db,
        page=page,
        limit=limit,
        search=search
    )


@app.get(
    "/clinics/{clinic_id}",
    response_model=ClinicDetailResponse
)
def get_clinic(
    clinic_id: int,
    db: Session = Depends(get_db)
):

    clinic = get_clinic_by_id(db, clinic_id)

    if clinic is None:
        raise HTTPException(
            status_code=404,
            detail="Clinic not found."
        )

    return clinic



@app.post(
    "/doctors",
    response_model=DoctorResponse,
    status_code=201
)
def create_new_doctor(
    doctor: DoctorCreate,
    db: Session = Depends(get_db)
):
    return create_doctor(db, doctor)


@app.get(
    "/doctors/{doctor_id}",
    response_model=DoctorResponse
)
def get_doctor(
    doctor_id: int,
    db: Session = Depends(get_db)
):

    doctor = get_doctor_by_id(db, doctor_id)

    if doctor is None:
        raise HTTPException(
            status_code=404,
            detail="Doctor not found."
        )

    return doctor


@app.patch(
    "/doctors/{doctor_id}",
    response_model=DoctorResponse
)
def patch_doctor(
    doctor_id: int,
    doctor_update: DoctorUpdate,
    db: Session = Depends(get_db)
):

    doctor = update_doctor(
        db,
        doctor_id,
        doctor_update
    )

    if doctor is None:
        raise HTTPException(
            status_code=404,
            detail="Doctor not found."
        )

    return doctor


@app.get(
    "/doctors",
    response_model=list[DoctorResponse]
)
def get_doctor_list(
    clinic_id: int,
    db: Session = Depends(get_db)
):

    return get_doctors_by_clinic(
        db,
        clinic_id
    )




@app.delete(
    "/licenses/{license_id}"
)
def remove_license(
    license_id: int,
    db: Session = Depends(get_db)
):

    deleted = delete_license(
        db,
        license_id
    )

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="License not found."
        )

    return {
        "message": "Deleted"
    }
