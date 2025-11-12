"""
Product and Service routes
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from motor.motor_asyncio import AsyncIOMotorDatabase
from datetime import datetime
from typing import Optional, List

from app.schemas import (
    ProductCreate, ProductUpdate, ProductResponse,
    ServiceCreate, ServiceUpdate, ServiceResponse,
    SearchRequest
)
from app.middleware import get_current_user, require_vendor_or_broker
from app.utils import get_database, logger
from app.models import ProductCategory, ServiceCategory

router = APIRouter(prefix="/marketplace", tags=["Products & Services"])


# ========== Product Endpoints ==========

@router.post("/products", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
async def create_product(
    product: ProductCreate,
    current_user: dict = Depends(require_vendor_or_broker),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """
    Create a new product (Vendor/Broker only)
    
    **Post-Login API** - Requires Vendor or Broker role
    """
    try:
        product_data = product.dict()
        product_data.update({
            "_id": f"prod_{datetime.utcnow().timestamp()}_{current_user['_id']}",
            "vendor_id": current_user["_id"],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        })
        
        await db.products.insert_one(product_data)
        
        logger.info(f"Product created: {product_data['_id']} by {current_user['_id']}")
        
        return ProductResponse(
            id=product_data["_id"],
            vendor_id=product_data["vendor_id"],
            vendor_name=current_user.get("full_name"),
            created_at=product_data["created_at"],
            updated_at=product_data["updated_at"],
            **product.dict()
        )
        
    except Exception as e:
        logger.error(f"Error creating product: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create product"
        )


@router.get("/products/search", response_model=List[ProductResponse])
async def search_products(
    query: Optional[str] = Query(None, description="Search query"),
    category: Optional[ProductCategory] = None,
    vehicle_make: Optional[str] = None,
    vehicle_model: Optional[str] = None,
    min_price: Optional[float] = Query(None, ge=0),
    max_price: Optional[float] = Query(None, ge=0),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """
    Search products
    
    **Public API** - No authentication required
    
    Supports full-text search and filtering by category, vehicle model, price range
    """
    try:
        # Build query
        search_query = {"is_active": True}
        
        if query:
            search_query["$text"] = {"$search": query}
        
        if category:
            search_query["category"] = category.value
        
        if vehicle_make:
            search_query["vehicle_make"] = {"$regex": vehicle_make, "$options": "i"}
        
        if vehicle_model:
            search_query["vehicle_model"] = {"$regex": vehicle_model, "$options": "i"}
        
        if min_price is not None or max_price is not None:
            search_query["price"] = {}
            if min_price is not None:
                search_query["price"]["$gte"] = min_price
            if max_price is not None:
                search_query["price"]["$lte"] = max_price
        
        # Execute query
        skip = (page - 1) * limit
        cursor = db.products.find(search_query).skip(skip).limit(limit)
        products = await cursor.to_list(length=limit)
        
        # Get vendor names
        vendor_ids = list(set(p["vendor_id"] for p in products))
        vendors = await db.users.find(
            {"_id": {"$in": vendor_ids}},
            {"_id": 1, "full_name": 1}
        ).to_list(length=len(vendor_ids))
        
        vendor_map = {v["_id"]: v.get("full_name") for v in vendors}
        
        return [
            ProductResponse(
                id=p["_id"],
                vendor_id=p["vendor_id"],
                vendor_name=vendor_map.get(p["vendor_id"]),
                name=p["name"],
                description=p["description"],
                category=p["category"],
                price=p["price"],
                vehicle_make=p.get("vehicle_make"),
                vehicle_model=p.get("vehicle_model"),
                vehicle_year=p.get("vehicle_year"),
                images=p.get("images", []),
                stock_quantity=p.get("stock_quantity", 0),
                is_active=p["is_active"],
                created_at=p["created_at"],
                updated_at=p["updated_at"]
            )
            for p in products
        ]
        
    except Exception as e:
        logger.error(f"Error searching products: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to search products"
        )


@router.get("/products/{product_id}", response_model=ProductResponse)
async def get_product(
    product_id: str,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """
    Get product by ID
    
    **Public API** - No authentication required
    """
    try:
        product = await db.products.find_one({"_id": product_id, "is_active": True})
        
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found"
            )
        
        # Get vendor name
        vendor = await db.users.find_one({"_id": product["vendor_id"]})
        
        return ProductResponse(
            id=product["_id"],
            vendor_id=product["vendor_id"],
            vendor_name=vendor.get("full_name") if vendor else None,
            name=product["name"],
            description=product["description"],
            category=product["category"],
            price=product["price"],
            vehicle_make=product.get("vehicle_make"),
            vehicle_model=product.get("vehicle_model"),
            vehicle_year=product.get("vehicle_year"),
            images=product.get("images", []),
            stock_quantity=product.get("stock_quantity", 0),
            is_active=product["is_active"],
            created_at=product["created_at"],
            updated_at=product["updated_at"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting product: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get product"
        )


@router.put("/products/{product_id}", response_model=ProductResponse)
async def update_product(
    product_id: str,
    product_update: ProductUpdate,
    current_user: dict = Depends(require_vendor_or_broker),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """
    Update product (Vendor/Broker only - own products)
    
    **Post-Login API** - Requires Vendor or Broker role
    """
    try:
        # Check ownership
        product = await db.products.find_one({"_id": product_id})
        
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found"
            )
        
        if product["vendor_id"] != current_user["_id"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to update this product"
            )
        
        # Update product
        update_data = {
            k: v for k, v in product_update.dict(exclude_unset=True).items()
            if v is not None
        }
        
        if not update_data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No data provided for update"
            )
        
        update_data["updated_at"] = datetime.utcnow()
        
        await db.products.update_one(
            {"_id": product_id},
            {"$set": update_data}
        )
        
        # Get updated product
        updated_product = await db.products.find_one({"_id": product_id})
        
        logger.info(f"Product updated: {product_id}")
        
        return ProductResponse(
            id=updated_product["_id"],
            vendor_id=updated_product["vendor_id"],
            vendor_name=current_user.get("full_name"),
            name=updated_product["name"],
            description=updated_product["description"],
            category=updated_product["category"],
            price=updated_product["price"],
            vehicle_make=updated_product.get("vehicle_make"),
            vehicle_model=updated_product.get("vehicle_model"),
            vehicle_year=updated_product.get("vehicle_year"),
            images=updated_product.get("images", []),
            stock_quantity=updated_product.get("stock_quantity", 0),
            is_active=updated_product["is_active"],
            created_at=updated_product["created_at"],
            updated_at=updated_product["updated_at"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating product: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update product"
        )


@router.delete("/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(
    product_id: str,
    current_user: dict = Depends(require_vendor_or_broker),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """
    Delete product (soft delete)
    
    **Post-Login API** - Requires Vendor or Broker role
    """
    try:
        # Check ownership
        product = await db.products.find_one({"_id": product_id})
        
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found"
            )
        
        if product["vendor_id"] != current_user["_id"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to delete this product"
            )
        
        # Soft delete
        await db.products.update_one(
            {"_id": product_id},
            {
                "$set": {
                    "is_active": False,
                    "updated_at": datetime.utcnow()
                }
            }
        )
        
        logger.info(f"Product deleted: {product_id}")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting product: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete product"
        )


# ========== Service Endpoints (Similar to Products) ==========

@router.post("/services", response_model=ServiceResponse, status_code=status.HTTP_201_CREATED)
async def create_service(
    service: ServiceCreate,
    current_user: dict = Depends(require_vendor_or_broker),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Create a new service (Vendor/Broker only)"""
    try:
        service_data = service.dict()
        service_data.update({
            "_id": f"serv_{datetime.utcnow().timestamp()}_{current_user['_id']}",
            "vendor_id": current_user["_id"],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        })
        
        await db.services.insert_one(service_data)
        
        logger.info(f"Service created: {service_data['_id']}")
        
        return ServiceResponse(
            id=service_data["_id"],
            vendor_id=service_data["vendor_id"],
            vendor_name=current_user.get("full_name"),
            created_at=service_data["created_at"],
            updated_at=service_data["updated_at"],
            **service.dict()
        )
        
    except Exception as e:
        logger.error(f"Error creating service: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create service"
        )


@router.get("/services/search", response_model=List[ServiceResponse])
async def search_services(
    query: Optional[str] = Query(None),
    category: Optional[ServiceCategory] = None,
    vehicle_model: Optional[str] = None,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Search services - Public API"""
    try:
        search_query = {"is_active": True}
        
        if query:
            search_query["$text"] = {"$search": query}
        
        if category:
            search_query["category"] = category.value
        
        if vehicle_model:
            search_query["vehicle_model"] = {"$regex": vehicle_model, "$options": "i"}
        
        skip = (page - 1) * limit
        cursor = db.services.find(search_query).skip(skip).limit(limit)
        services = await cursor.to_list(length=limit)
        
        # Get vendor names
        vendor_ids = list(set(s["vendor_id"] for s in services))
        vendors = await db.users.find(
            {"_id": {"$in": vendor_ids}},
            {"_id": 1, "full_name": 1}
        ).to_list(length=len(vendor_ids))
        
        vendor_map = {v["_id"]: v.get("full_name") for v in vendors}
        
        return [
            ServiceResponse(
                id=s["_id"],
                vendor_id=s["vendor_id"],
                vendor_name=vendor_map.get(s["vendor_id"]),
                name=s["name"],
                description=s["description"],
                category=s["category"],
                price=s["price"],
                duration_minutes=s.get("duration_minutes"),
                vehicle_make=s.get("vehicle_make"),
                vehicle_model=s.get("vehicle_model"),
                vehicle_year=s.get("vehicle_year"),
                images=s.get("images", []),
                is_active=s["is_active"],
                created_at=s["created_at"],
                updated_at=s["updated_at"]
            )
            for s in services
        ]
        
    except Exception as e:
        logger.error(f"Error searching services: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to search services"
        )

