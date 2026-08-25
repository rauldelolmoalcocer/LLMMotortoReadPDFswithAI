from typing import List, Optional

from pydantic import BaseModel


class Degree(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    abbreviation: Optional[str] = None


class Session(BaseModel):
    day: Optional[str] = None
    start_time: Optional[str] = None
    end_time: Optional[str] = None
    subject: Optional[str] = None
    subgroup: Optional[str] = None
    classroom: Optional[str] = None


class PageResult(BaseModel):
    page: int
    academic_year: Optional[str] = None
    degree: Optional[Degree] = None
    quarter: Optional[int] = None
    course: Optional[int] = None
    semester: Optional[int] = None
    group: Optional[str] = None
    sessions: List[Session] = []
