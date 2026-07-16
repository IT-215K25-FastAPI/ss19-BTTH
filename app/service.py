from typing import Optional

from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from models import Clinic, Doctor, License
from schemas import ClinicCreate, DoctorCreate, DoctorUpdate



def create_clinic(db: Session, clinic_data: ClinicCreate) -> Clinic:
    try:
        clinic = Clinic(
            clinic_name=clinic_data.clinic_name,
            specialty=clinic_data.specialty
        )

        db.add(clinic)
        db.commit()
        db.refresh(clinic)

        return clinic

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Clinic data is invalid."
        )

    except Exception:
        db.rollback()
        raise


def get_clinic_by_id(db: Session, clinic_id: int) -> Optional[Clinic]:
    return db.query(Clinic).filter(Clinic.id == clinic_id).first()


def get_all_clinics(
    db: Session,
    page: int = 1,
    limit: int = 10,
    search: str = ""
):
    query = db.query(Clinic)

    if search:
        query = query.filter(
            Clinic.clinic_name.ilike(f"%{search}%")
        )

    total = query.count()

    clinics = (
        query
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )

    total_pages = (total + limit - 1) // limit

    return {
        "page": page,
        "limit": limit,
        "total": total,
        "total_pages": total_pages,
        "data": clinics
    }



def create_doctor(
    db: Session,
    doctor_data: DoctorCreate
) -> Doctor:

    clinic = (
        db.query(Clinic)
        .filter(Clinic.id == doctor_data.clinic_id)
        .first()
    )

    if clinic is None:
        raise HTTPException(
            status_code=400,
            detail="Clinic not found."
        )

    existed = (
        db.query(Doctor)
        .filter(Doctor.doctor_code == doctor_data.doctor_code)
        .first()
    )

    if existed:
        raise HTTPException(
            status_code=409,
            detail="Doctor code already exists."
        )

    try:
        doctor = Doctor(
            doctor_code=doctor_data.doctor_code,
            salary=doctor_data.salary,
            clinic_id=doctor_data.clinic_id
        )

        db.add(doctor)
        db.commit()
        db.refresh(doctor)

        return doctor

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Cannot create doctor."
        )

    except Exception:
        db.rollback()
        raise


def get_doctor_by_id(
    db: Session,
    doctor_id: int
) -> Optional[Doctor]:

    return (
        db.query(Doctor)
        .filter(Doctor.id == doctor_id)
        .first()
    )


def get_doctors_by_clinic(
    db: Session,
    clinic_id: int
):

    return (
        db.query(Doctor)
        .filter(Doctor.clinic_id == clinic_id)
        .all()
    )


def update_doctor(
    db: Session,
    doctor_id: int,
    doctor_update: DoctorUpdate
) -> Optional[Doctor]:

    doctor = (
        db.query(Doctor)
        .filter(Doctor.id == doctor_id)
        .first()
    )

    if doctor is None:
        return None

    if doctor_update.clinic_id is not None:

        clinic = (
            db.query(Clinic)
            .filter(
                Clinic.id == doctor_update.clinic_id
            )
            .first()
        )

        if clinic is None:
            raise HTTPException(
                status_code=400,
                detail="Clinic not found."
            )

    data = doctor_update.model_dump(
        exclude_unset=True
    )

    try:

        for key, value in data.items():
            setattr(doctor, key, value)

        db.commit()
        db.refresh(doctor)

        return doctor

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Update failed."
        )

    except Exception:
        db.rollback()
        raise




def delete_license(
    db: Session,
    license_id: int
) -> bool:

    license_obj = (
        db.query(License)
        .filter(License.id == license_id)
        .first()
    )

    if license_obj is None:
        return False

    try:

        db.delete(license_obj)
        db.commit()

        return True

    except Exception:
        db.rollback()
        raise