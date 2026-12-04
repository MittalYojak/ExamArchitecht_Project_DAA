"""Scenario contract. A registration couples a student and exam across programme boundaries."""
from datetime import date,time
from collections import Counter
from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

Id=Annotated[str,StringConstraints(pattern=r'^[A-Za-z0-9][A-Za-z0-9_-]{0,39}$')]
class Record(BaseModel):
    model_config=ConfigDict(extra='forbid')
class Student(Record):
    id:Id
    programme:Id
    semester:int=Field(ge=1,le=16)
    accessible:bool=False
class Subject(Record):
    id:Id
    name:str=Field(min_length=1,max_length=120)
    department:Id
    minutes:int=Field(default=120,ge=1,le=480)
    difficulty:int=Field(default=1,ge=1,le=5)
    allowed:list[Id]|None=None
    locked:Id|None=None
    credits:int=Field(default=4,ge=1,le=20)
class Registration(Record):
    student:Id
    subject:Id
    kind:Literal['regular','backlog','elective']='regular'
class Slot(Record):
    id:Id
    day:date
    start:time
    end:time
    @model_validator(mode='after')
    def interval(self):
        if self.end<=self.start or any(t.tzinfo or t.second or t.microsecond for t in (self.start,self.end)):
            raise ValueError('Use same-day, minute-resolution local times with start before end.')
        return self
class Room(Record):
    id:Id
    building:Id
    rows:int=Field(ge=1,le=50)
    cols:int=Field(ge=1,le=50)
    blocked:list[int]=[]
    accessible:list[int]=[]
    closed:list[Id]=[]
    @model_validator(mode='after')
    def layout(self):
        for seq in (self.blocked,self.accessible):
            if len(seq)!=len(set(seq)) or any(i<1 or i>self.rows*self.cols for i in seq):
                raise ValueError('Invalid or duplicate seat number.')
        if set(self.blocked)&set(self.accessible):raise ValueError('Accessible seats cannot be blocked.')
        return self
class Faculty(Record):
    id:Id
    department:Id
    unavailable:list[Id]=[]
    daily_limit:int=Field(default=2,ge=1,le=20)
class Policy(Record):
    holidays:list[date]=[]
    mixed:bool=True
    staff_per_room:int=Field(default=1,ge=1,le=5)
    packing:Literal['best','first']='best'
    weights:dict[str,float]={'same_day':40,'consecutive':12,'preparation':8,'period':8,'faculty':5,'space':5,'travel':2,'load':5,'stability':15}
    @model_validator(mode='after')
    def weights_valid(self):
        import math
        allowed={'same_day','consecutive','preparation','period','faculty','space','travel','load','stability'}
        if not self.weights or self.weights.keys()-allowed or not all(math.isfinite(v) and 0<=v<=100 for v in self.weights.values()) or not sum(self.weights.values()):
            raise ValueError('Use known nonnegative weights and at least one positive weight.')
        return self
class Scenario(Record):
    name:str=Field(min_length=1,max_length=100)
    university:str='Demonstration University'
    year:int=2026
    students:list[Student]=Field(min_length=1,max_length=25000)
    subjects:list[Subject]=Field(min_length=1,max_length=700)
    registrations:list[Registration]=Field(min_length=1,max_length=200000)
    slots:list[Slot]=Field(min_length=1,max_length=150)
    rooms:list[Room]=Field(min_length=1,max_length=200)
    faculty:list[Faculty]=Field(min_length=1,max_length=1000)
    policy:Policy=Policy()
    @model_validator(mode='after')
    def references(self):
        indexes={}
        for field in ('students','subjects','slots','rooms','faculty'):
            ids=[x.id for x in getattr(self,field)]
            if len(ids)!=len(set(ids)):raise ValueError(f'{field}: duplicate ID.')
            indexes[field]=set(ids)
        seen=set()
        for i,r in enumerate(self.registrations,2):
            key=r.student,r.subject
            if r.student not in indexes['students'] or r.subject not in indexes['subjects'] or key in seen:
                raise ValueError(f'Registrations row {i}: unknown or duplicate {key}.')
            seen.add(key)
        if indexes['subjects']-{e for _,e in seen}:raise ValueError('Every subject needs at least one registration.')
        for item in [*self.subjects,*self.rooms,*self.faculty]:
            refs=(getattr(item,'allowed',None) or [])+getattr(item,'closed',[])+getattr(item,'unavailable',[])
            if getattr(item,'locked',None):refs.append(item.locked)
            if set(refs)-indexes['slots']:raise ValueError(f'{item.id}: unknown slot.')
        return self

def minute(t): return t.hour*60+t.minute
def overlaps(a,b,da=None,db=None):
    return a.day==b.day and minute(a.start)<(minute(b.start)+db if db else minute(b.end)) and minute(b.start)<(minute(a.start)+da if da else minute(a.end))
def permitted(s,e,t):
    return (not e.locked or t.id==e.locked) and (e.allowed is None or t.id in e.allowed) and t.day not in s.policy.holidays and minute(t.end)-minute(t.start)>=e.minutes
def closed(slot, ids, slots):
    return any(overlaps(slot,slots[i]) for i in ids)
