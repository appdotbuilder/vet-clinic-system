from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime, date, time
from typing import Optional, List
from decimal import Decimal
from enum import Enum


# Enums for role-based access control
class UserRole(str, Enum):
    STAFF = "staff"  # Registration
    DOCTOR = "doctor"  # Diagnosis, prescriptions
    MANAGER = "manager"  # Reports, registration, inventory


class PetSpecies(str, Enum):
    DOG = "dog"
    CAT = "cat"
    BIRD = "bird"
    RABBIT = "rabbit"
    HAMSTER = "hamster"
    GUINEA_PIG = "guinea_pig"
    OTHER = "other"


class Gender(str, Enum):
    MALE = "male"
    FEMALE = "female"
    UNKNOWN = "unknown"


class AppointmentStatus(str, Enum):
    SCHEDULED = "scheduled"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    NO_SHOW = "no_show"


class MedicalRecordType(str, Enum):
    CHECKUP = "checkup"
    VACCINATION = "vaccination"
    SURGERY = "surgery"
    EMERGENCY = "emergency"
    FOLLOW_UP = "follow_up"


class InventoryCategory(str, Enum):
    MEDICINE = "medicine"
    MEDICAL_SUPPLY = "medical_supply"
    EQUIPMENT = "equipment"
    FOOD = "food"
    OTHER = "other"


# User management
class User(SQLModel, table=True):
    __tablename__ = "users"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(max_length=50, unique=True)
    email: str = Field(max_length=255, unique=True)
    full_name: str = Field(max_length=100)
    role: UserRole
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Doctor-specific fields
    license_number: Optional[str] = Field(default=None, max_length=50)
    specialization: Optional[str] = Field(default=None, max_length=100)

    # Relationships
    schedules: List["DoctorSchedule"] = Relationship(back_populates="doctor")
    appointments: List["Appointment"] = Relationship(back_populates="doctor")
    medical_records: List["MedicalRecord"] = Relationship(back_populates="doctor")
    prescriptions: List["Prescription"] = Relationship(back_populates="doctor")


# Pet owners
class Owner(SQLModel, table=True):
    __tablename__ = "owners"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    full_name: str = Field(max_length=100)
    phone: str = Field(max_length=20)
    email: Optional[str] = Field(default=None, max_length=255)
    address: str = Field(max_length=500)
    emergency_contact: Optional[str] = Field(default=None, max_length=100)
    emergency_phone: Optional[str] = Field(default=None, max_length=20)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    pets: List["Pet"] = Relationship(back_populates="owner")


# Pet patients
class Pet(SQLModel, table=True):
    __tablename__ = "pets"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=100)
    species: PetSpecies
    breed: Optional[str] = Field(default=None, max_length=100)
    gender: Gender
    birth_date: Optional[date] = Field(default=None)
    weight: Optional[Decimal] = Field(default=None, decimal_places=2)
    color: Optional[str] = Field(default=None, max_length=50)
    microchip_number: Optional[str] = Field(default=None, max_length=50, unique=True)
    notes: Optional[str] = Field(default=None, max_length=1000)
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Foreign keys
    owner_id: int = Field(foreign_key="owners.id")

    # Relationships
    owner: Owner = Relationship(back_populates="pets")
    appointments: List["Appointment"] = Relationship(back_populates="pet")
    medical_records: List["MedicalRecord"] = Relationship(back_populates="pet")


# Doctor schedules
class DoctorSchedule(SQLModel, table=True):
    __tablename__ = "doctor_schedules"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    day_of_week: int = Field(ge=0, le=6)  # 0 = Monday, 6 = Sunday
    start_time: time
    end_time: time
    is_available: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Foreign keys
    doctor_id: int = Field(foreign_key="users.id")

    # Relationships
    doctor: User = Relationship(back_populates="schedules")


# Appointments
class Appointment(SQLModel, table=True):
    __tablename__ = "appointments"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    appointment_date: date
    appointment_time: time
    duration_minutes: int = Field(default=30, ge=15, le=180)
    reason: str = Field(max_length=500)
    status: AppointmentStatus = Field(default=AppointmentStatus.SCHEDULED)
    notes: Optional[str] = Field(default=None, max_length=1000)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Foreign keys
    pet_id: int = Field(foreign_key="pets.id")
    doctor_id: int = Field(foreign_key="users.id")

    # Relationships
    pet: Pet = Relationship(back_populates="appointments")
    doctor: User = Relationship(back_populates="appointments")
    medical_record: Optional["MedicalRecord"] = Relationship(back_populates="appointment")


# Medical records
class MedicalRecord(SQLModel, table=True):
    __tablename__ = "medical_records"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    record_type: MedicalRecordType
    visit_date: date
    chief_complaint: str = Field(max_length=500)
    examination_findings: str = Field(max_length=2000)
    diagnosis: str = Field(max_length=1000)
    treatment_plan: str = Field(max_length=2000)
    follow_up_date: Optional[date] = Field(default=None)
    notes: Optional[str] = Field(default=None, max_length=1000)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Foreign keys
    pet_id: int = Field(foreign_key="pets.id")
    doctor_id: int = Field(foreign_key="users.id")
    appointment_id: Optional[int] = Field(default=None, foreign_key="appointments.id")

    # Relationships
    pet: Pet = Relationship(back_populates="medical_records")
    doctor: User = Relationship(back_populates="medical_records")
    appointment: Optional[Appointment] = Relationship(back_populates="medical_record")
    prescriptions: List["Prescription"] = Relationship(back_populates="medical_record")


# Inventory management
class InventoryItem(SQLModel, table=True):
    __tablename__ = "inventory_items"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=200)
    category: InventoryCategory
    description: Optional[str] = Field(default=None, max_length=1000)
    unit: str = Field(max_length=20)  # pieces, bottles, kg, etc.
    current_stock: int = Field(default=0, ge=0)
    minimum_stock: int = Field(default=0, ge=0)
    unit_price: Decimal = Field(default=Decimal("0"), decimal_places=2)
    supplier: Optional[str] = Field(default=None, max_length=200)
    expiry_date: Optional[date] = Field(default=None)
    batch_number: Optional[str] = Field(default=None, max_length=50)
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    prescription_items: List["PrescriptionItem"] = Relationship(back_populates="inventory_item")
    stock_movements: List["StockMovement"] = Relationship(back_populates="inventory_item")


# Stock movement tracking
class StockMovement(SQLModel, table=True):
    __tablename__ = "stock_movements"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    movement_type: str = Field(max_length=20)  # in, out, adjustment
    quantity: int
    unit_price: Optional[Decimal] = Field(default=None, decimal_places=2)
    reference_number: Optional[str] = Field(default=None, max_length=100)
    notes: Optional[str] = Field(default=None, max_length=500)
    movement_date: datetime = Field(default_factory=datetime.utcnow)

    # Foreign keys
    inventory_item_id: int = Field(foreign_key="inventory_items.id")

    # Relationships
    inventory_item: InventoryItem = Relationship(back_populates="stock_movements")


# Prescriptions
class Prescription(SQLModel, table=True):
    __tablename__ = "prescriptions"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    prescription_date: date
    instructions: str = Field(max_length=2000)
    status: str = Field(default="active", max_length=20)  # active, completed, cancelled
    total_amount: Decimal = Field(default=Decimal("0"), decimal_places=2)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Foreign keys
    medical_record_id: int = Field(foreign_key="medical_records.id")
    doctor_id: int = Field(foreign_key="users.id")

    # Relationships
    medical_record: MedicalRecord = Relationship(back_populates="prescriptions")
    doctor: User = Relationship(back_populates="prescriptions")
    prescription_items: List["PrescriptionItem"] = Relationship(back_populates="prescription")


# Prescription items
class PrescriptionItem(SQLModel, table=True):
    __tablename__ = "prescription_items"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    quantity: int = Field(ge=1)
    dosage: str = Field(max_length=200)
    frequency: str = Field(max_length=200)
    duration: str = Field(max_length=100)
    instructions: Optional[str] = Field(default=None, max_length=500)
    unit_price: Decimal = Field(default=Decimal("0"), decimal_places=2)
    total_price: Decimal = Field(default=Decimal("0"), decimal_places=2)

    # Foreign keys
    prescription_id: int = Field(foreign_key="prescriptions.id")
    inventory_item_id: int = Field(foreign_key="inventory_items.id")

    # Relationships
    prescription: Prescription = Relationship(back_populates="prescription_items")
    inventory_item: InventoryItem = Relationship(back_populates="prescription_items")


# Non-persistent schemas for validation and forms


# Owner schemas
class OwnerCreate(SQLModel, table=False):
    full_name: str = Field(max_length=100)
    phone: str = Field(max_length=20)
    email: Optional[str] = Field(default=None, max_length=255)
    address: str = Field(max_length=500)
    emergency_contact: Optional[str] = Field(default=None, max_length=100)
    emergency_phone: Optional[str] = Field(default=None, max_length=20)


class OwnerUpdate(SQLModel, table=False):
    full_name: Optional[str] = Field(default=None, max_length=100)
    phone: Optional[str] = Field(default=None, max_length=20)
    email: Optional[str] = Field(default=None, max_length=255)
    address: Optional[str] = Field(default=None, max_length=500)
    emergency_contact: Optional[str] = Field(default=None, max_length=100)
    emergency_phone: Optional[str] = Field(default=None, max_length=20)


# Pet schemas
class PetCreate(SQLModel, table=False):
    name: str = Field(max_length=100)
    species: PetSpecies
    breed: Optional[str] = Field(default=None, max_length=100)
    gender: Gender
    birth_date: Optional[date] = Field(default=None)
    weight: Optional[Decimal] = Field(default=None, decimal_places=2)
    color: Optional[str] = Field(default=None, max_length=50)
    microchip_number: Optional[str] = Field(default=None, max_length=50)
    notes: Optional[str] = Field(default=None, max_length=1000)
    owner_id: int


class PetUpdate(SQLModel, table=False):
    name: Optional[str] = Field(default=None, max_length=100)
    species: Optional[PetSpecies] = Field(default=None)
    breed: Optional[str] = Field(default=None, max_length=100)
    gender: Optional[Gender] = Field(default=None)
    birth_date: Optional[date] = Field(default=None)
    weight: Optional[Decimal] = Field(default=None, decimal_places=2)
    color: Optional[str] = Field(default=None, max_length=50)
    microchip_number: Optional[str] = Field(default=None, max_length=50)
    notes: Optional[str] = Field(default=None, max_length=1000)


# Appointment schemas
class AppointmentCreate(SQLModel, table=False):
    appointment_date: date
    appointment_time: time
    duration_minutes: int = Field(default=30, ge=15, le=180)
    reason: str = Field(max_length=500)
    pet_id: int
    doctor_id: int


class AppointmentUpdate(SQLModel, table=False):
    appointment_date: Optional[date] = Field(default=None)
    appointment_time: Optional[time] = Field(default=None)
    duration_minutes: Optional[int] = Field(default=None, ge=15, le=180)
    reason: Optional[str] = Field(default=None, max_length=500)
    status: Optional[AppointmentStatus] = Field(default=None)
    notes: Optional[str] = Field(default=None, max_length=1000)


# Medical record schemas
class MedicalRecordCreate(SQLModel, table=False):
    record_type: MedicalRecordType
    visit_date: date
    chief_complaint: str = Field(max_length=500)
    examination_findings: str = Field(max_length=2000)
    diagnosis: str = Field(max_length=1000)
    treatment_plan: str = Field(max_length=2000)
    follow_up_date: Optional[date] = Field(default=None)
    notes: Optional[str] = Field(default=None, max_length=1000)
    pet_id: int
    doctor_id: int
    appointment_id: Optional[int] = Field(default=None)


class MedicalRecordUpdate(SQLModel, table=False):
    record_type: Optional[MedicalRecordType] = Field(default=None)
    chief_complaint: Optional[str] = Field(default=None, max_length=500)
    examination_findings: Optional[str] = Field(default=None, max_length=2000)
    diagnosis: Optional[str] = Field(default=None, max_length=1000)
    treatment_plan: Optional[str] = Field(default=None, max_length=2000)
    follow_up_date: Optional[date] = Field(default=None)
    notes: Optional[str] = Field(default=None, max_length=1000)


# Inventory schemas
class InventoryItemCreate(SQLModel, table=False):
    name: str = Field(max_length=200)
    category: InventoryCategory
    description: Optional[str] = Field(default=None, max_length=1000)
    unit: str = Field(max_length=20)
    current_stock: int = Field(default=0, ge=0)
    minimum_stock: int = Field(default=0, ge=0)
    unit_price: Decimal = Field(default=Decimal("0"), decimal_places=2)
    supplier: Optional[str] = Field(default=None, max_length=200)
    expiry_date: Optional[date] = Field(default=None)
    batch_number: Optional[str] = Field(default=None, max_length=50)


class InventoryItemUpdate(SQLModel, table=False):
    name: Optional[str] = Field(default=None, max_length=200)
    category: Optional[InventoryCategory] = Field(default=None)
    description: Optional[str] = Field(default=None, max_length=1000)
    unit: Optional[str] = Field(default=None, max_length=20)
    current_stock: Optional[int] = Field(default=None, ge=0)
    minimum_stock: Optional[int] = Field(default=None, ge=0)
    unit_price: Optional[Decimal] = Field(default=None, decimal_places=2)
    supplier: Optional[str] = Field(default=None, max_length=200)
    expiry_date: Optional[date] = Field(default=None)
    batch_number: Optional[str] = Field(default=None, max_length=50)


# User schemas
class UserCreate(SQLModel, table=False):
    username: str = Field(max_length=50)
    email: str = Field(max_length=255)
    full_name: str = Field(max_length=100)
    role: UserRole
    license_number: Optional[str] = Field(default=None, max_length=50)
    specialization: Optional[str] = Field(default=None, max_length=100)


class UserUpdate(SQLModel, table=False):
    username: Optional[str] = Field(default=None, max_length=50)
    email: Optional[str] = Field(default=None, max_length=255)
    full_name: Optional[str] = Field(default=None, max_length=100)
    role: Optional[UserRole] = Field(default=None)
    is_active: Optional[bool] = Field(default=None)
    license_number: Optional[str] = Field(default=None, max_length=50)
    specialization: Optional[str] = Field(default=None, max_length=100)


# Prescription schemas
class PrescriptionCreate(SQLModel, table=False):
    prescription_date: date
    instructions: str = Field(max_length=2000)
    medical_record_id: int
    doctor_id: int


class PrescriptionItemCreate(SQLModel, table=False):
    quantity: int = Field(ge=1)
    dosage: str = Field(max_length=200)
    frequency: str = Field(max_length=200)
    duration: str = Field(max_length=100)
    instructions: Optional[str] = Field(default=None, max_length=500)
    prescription_id: int
    inventory_item_id: int


# Doctor schedule schemas
class DoctorScheduleCreate(SQLModel, table=False):
    day_of_week: int = Field(ge=0, le=6)
    start_time: time
    end_time: time
    doctor_id: int


class DoctorScheduleUpdate(SQLModel, table=False):
    start_time: Optional[time] = Field(default=None)
    end_time: Optional[time] = Field(default=None)
    is_available: Optional[bool] = Field(default=None)
