#Synchronous Execution and Asynchrnous 
#Sync --> function waits for an operation to finish
#Async --> can suspend while waiting for an awaitable operation
'''
import time
def task(name):
    """TO illustrate basic execution"""
    time.sleep(2)
    print(name,"Completed")
task("Order for yash:")
task("Order for SAndeep:")
task("Order for Sarat:")'''
#Concurrent-order
'''import asyncio
async def task(name):
    await asyncio.sleep(2)
    print(name,"Completed")

async def main():
    await asyncio.gather(task("Order: A"),
                         task("Order: B"),
                         task("Order: C"))

asyncio.run(main())'''


#USe async def with non-blocking, awaiting libraries.. -> FASTAPI
#FastApi runs ordinary route function, in a thread pool..

#Pydantic --> Python data validation and serialization libary


from fastapi import FastAPI
import uvicorn
#Create an object 
app = FastAPI(title="Welcome")
@app.get('/')
def home():
    return{"message":"Welcome to Journey of FastAPI",
           "batch":"PFS-VSKP-006,005",
           "names": ["Manoj","Teja"]
           }
if __name__ == "__main__":
    uvicorn.run(app,port=8002)