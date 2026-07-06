from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, EmailStr
from typing import Literal

app = FastAPI()

assets=[
{"id":1,"serial_number":"SN-MAC-01","model":"MacBook Pro M3","stock_available":5,"status":"READY"},
{"id":2,"serial_number":"SN-DELL-02","model":"Dell UltraSharp 27","stock_available":10,"status":"READY"},
{"id":3,"serial_number":"SN-THINK-03","model":"ThinkPad X1 Carbon","stock_available":0,"status":"REPAIRING"}
]

allocations=[]
class Asset(BaseModel):
    serial_number:str
    model:str=Field(...,min_length=2,max_length=255)
    stock_available:int=Field(...,ge=0)
    status:Literal["READY","ALLOCATED","REPAIRING","SCRAPPED"]
class Allocation(BaseModel):
    asset_id:int
    employee_email:EmailStr
    allocated_quantity:int=Field(...,gt=0)
    start_date:str
    duration_months:int=Field(...,ge=1,le=12)
@app.post("/assets")
def add(a:Asset):
    if any(i["serial_number"]==a.serial_number for i in assets):
        raise HTTPException(400,"Serial exists")
    x={"id":len(assets)+1,**a.model_dump()}
    assets.append(x)
    return x

@app.get("/assets")
def get(keyword:str="",status:str="",min_stock:int=0):
    return [i for i in assets
            if keyword.lower() in i["serial_number"].lower()+i["model"].lower()
            and (not status or i["status"]==status)
            and i["stock_available"]>=min_stock]

@app.get("/assets/{id}")
def detail(id:int):
    for i in assets:
        if i["id"]==id:
            return i
    raise HTTPException(404,"Asset not found")
@app.put("/assets/{id}")
def update(id:int,a:Asset):
    for i,v in enumerate(assets):
        if v["id"]==id:
            assets[i]={"id":id,**a.model_dump()}
            return assets[i]
    raise HTTPException(404,"Asset not found")
@app.delete("/assets/{id}")
def delete(id:int):
    for i,v in enumerate(assets):
        if v["id"]==id:
            assets.pop(i)
            return {"message":"Deleted"}
    raise HTTPException(404,"Asset not found")
@app.post("/allocations")
def add_allocation(a:Allocation):
    asset=next((i for i in assets if i["id"]==a.asset_id),None)
    if not asset:
        raise HTTPException(404,"Asset not found")
    if asset["status"]!="READY":
        raise HTTPException(400,"Asset not ready")
    if a.allocated_quantity>asset["stock_available"]:
        raise HTTPException(400,"Not enough stock")
    asset["stock_available"]-=a.allocated_quantity
    x={"id":len(allocations)+1,**a.model_dump()}
    allocations.append(x)
    return x
@app.get("/allocations")
def get_allocation():
    return allocations