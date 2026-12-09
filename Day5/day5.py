#Product Search, Sorting, Filtering, Pagination
#Search by name q= mouse when searching for products with name containg "mouse"


from fastapi import FastAPI,HTTPException,Query,status,Response
from pydantic import BaseModel, Field
from typing import Annotated,Literal
from itertools import count
app = FastAPI(title="E-Commerce API")

class ProductInput(BaseModel):
    """Product"""
    model_config = {"extra":"forbid"} #this helps for avoiding extra field
    name:str | None = Field(default=None, min_length=2,max_length=100)
    price:float | None = Field(default= None, gt=0)
    stock:int | None = Field(default = None, ge=0)
class Product(ProductInput):
    id:int
products:dict[int,Product] = {}
product_ids = count(1)
@app.get('/')
def home():
    return {"message":"Welcome to e-commerce API"}
@app.get('/products')
def list_products(
    q: Annotated[str | None,Query(min_length=2)] = None,
    max_price : Annotated[float | None,Query(ge=0)]=None,
    in_stock:bool|None=None,
    sort: Literal["price_asc","price_desc"] | None = None,
    page: Annotated[int,Query(ge=1)]=1,
    page_size: Annotated[int,Query(ge=1,le=10)]=10,
):
    result = list(products.values())
    if q is not None:
        search = q.casefold()
        result = [
            product for product in result
            if search in product.name.casefold()
        ]
    if max_price is not None:
        result = [
            product for product in result
            if product.price <= max_price
        ]
    if in_stock is not None:
        result = [
            product for product in result
            if (product.stock>0) == in_stock
        ]
    if sort is not None:
        result.sort(
            key=lambda product:product.price,
            reverse=sort=="price_desc"
        )
    start = (page-1)*page_size #convert page number into Python list index, eg: page_size=2,page1 starts at index 0, page2 starts at index 2, page3 starts at index 4
    return result[start:start+page_size]

@app.get('/products/{product_id}',response_model=Product)
def get_products(product_id:int):
    product = products.get(product_id)
    if product is None:
        raise HTTPException(status_code=404,
                            detail="Product not Found")
    return product
@app.post('/products',response_model = Product,status_code=status.HTTP_201_CREATED)
def create_product(data:ProductInput):
    product= Product(id=next(product_ids),**data.model_dump())
    products[product.id] = product
    return product
@app.put("/products/{product_id}",response_model=Product)
def replace_product(product_id:int, data:ProductInput):
    if product_id not in products:
        raise HTTPException(status_code=404,
                            detail="Product_not_found")
    product = Product(id=product_id,**data.model_dump())
    products[product_id] = product
    return product

#patch route
@app.patch("/products/{product_id}",response_model=Product)
def update_product(product_id : int,data:ProductInput):
    product = products.get(product_id)
    if product is None:
        raise HTTPException(status_code=404,
                            detail="Product Not Found")
    changes = data.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(status_code = 404,
                            detail = "Send atleast one fields")
    if any(value is None for value in changes.values()):
        raise HTTPException(status_code = 422,
                            detail = "Omit fields you want to Keep")
    updated_product = product.model_copy(update=changes)
    products[product_id] = updated_product
    return updated_product

@app.delete("/products/{product.id}",
            status_code=status.HTTP_204_NO_CONTENT)
def deleted_product(product_id:int):
    deleted_product = products.pop(product_id,None)
    if deleted_product is None:
        raise HTTPException(status_code=404,
                            detail="Product not found")
    return Response(status_code = status.HTTP_204_NO_CONTENT)
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app,port=8003)

