import json
import os
import uuid
from decimal import Decimal
from datetime import datetime, UTC
import boto3
dynamodb = boto3.resource("dynamodb")
menu_table = dynamodb.Table(
    os.environ["MENU_TABLE"]
)
orders_table = dynamodb.Table(
    os.environ["ORDER_TABLE"]
)
ssm = boto3.client("ssm")
def decimal_default(obj):
    if isinstance(obj, Decimal):
        return float(obj)
    raise TypeError
def response(status, body):
    return {
        "statusCode": status,
        "headers": {
            "Content-Type": "application/json"
        },
        "body": json.dumps(
            body,
            default=decimal_default
        )
    }
# --------------------
# HOME
# --------------------
def get_home():
    return response(
        200,
        {
            "name": "Cafe",
            "welcome": (
                "Our café offers an assortment "
                "of delicious pastries and coffee."
            ),
            "hours": {
                "weekdays": "6:00 AM - 6:00 PM",
                "saturday": "7:00 AM - 7:00 PM",
                "sunday": "Closed"
            }
        }
    )
# --------------------
# ABOUT
# --------------------
def get_about():
    return response(
        200,
        {
            "owners": [
                "Frank",
                "Martha"
            ],
            "description":
                (
                    "Frank and Martha have been "
                    "adding sweetness to their "
                    "customers' lives since 2020."
                )
        }
    )
# --------------------
# CONTACT
# --------------------
def get_contact():
    return response(
        200,
        {
            "address":
                "123 Any Street, Any Town, USA",
            "phone":
                "+1-800-555-0193"
        }
    )
# --------------------
# MENU
# --------------------
def get_menu():
    result = menu_table.scan()
    return response(
        200,
        result["Items"]
    )
def get_menu_item(item_id):
    result = menu_table.get_item(
        Key={
            "itemId": item_id
        }
    )
    item = result.get("Item")
    if not item:
        return response(
            404,
            {"message": "Item not found"}
        )
    return response(
        200,
        item
    )
# --------------------
# CREATE ORDER
# --------------------
def create_order(event):
    body = json.loads(
        event.get("body", "{}")
    )
    customer = body["customerName"]
    items = body["items"]
    total = Decimal("0.00")
    for order_item in items:
        result = menu_table.get_item(
            Key={
                "itemId":
                    order_item["itemId"]
            }
        )
        menu_item = result["Item"]
        total += (
            Decimal(
                str(menu_item["price"])
            ) *
            Decimal(
                str(order_item["quantity"])
            )
        )
    order = {
        "orderId":
            str(uuid.uuid4()),
        "customerName":
            customer,
        "orderDate":
            datetime.now(
                UTC
            ).isoformat(),
        "status":
            "RECEIVED",
        "total":
            total,
        "items":
            items
    }
    orders_table.put_item(
        Item=order
    )
    return response(
        201,
        order
    )
# --------------------
# ORDER HISTORY
# --------------------
def list_orders():
    result = orders_table.scan()
    return response(
        200,
        result["Items"]
    )
# --------------------
# GET ORDER
# --------------------
def get_order(order_id):
    result = orders_table.get_item(
        Key={
            "orderId": order_id
        }
    )
    order = result.get("Item")
    if not order:
        return response(
            404,
            {
                "message":
                    "Order not found"
            }
        )
    return response(
        200,
        order
    )
# --------------------
# UPDATE STATUS
# --------------------
def update_order_status(
    order_id,
    event
):
    body = json.loads(
        event.get("body", "{}")
    )
    status = body["status"]
    valid_statuses = {
        "RECEIVED",
        "PREPARING",
        "READY",
        "COMPLETED",
        "CANCELLED"
    }
    if status not in valid_statuses:
        return response(
            400,
            {"message":
                 "Invalid status"}
        )
    orders_table.update_item(
        Key={
            "orderId": order_id
        },
        UpdateExpression=
            "SET #s = :status",
        ExpressionAttributeNames={
            "#s": "status"
        },
        ExpressionAttributeValues={
            ":status": status
        }
    )
    return response(
        200,
        {
            "orderId":
                order_id,
            "status":
                status
        }
    )
# --------------------
# SETTINGS
# --------------------
def get_settings():
    parameter = ssm.get_parameter(
        Name=os.environ[
            "SHOW_SERVER_INFO_PARAMETER"
        ]
    )
    return response(
        200,
        {
            "showServerInfo":
                parameter[
                    "Parameter"
                ]["Value"]
        }
    )
# --------------------
# SYSTEM INFO
# --------------------
def get_system_info():
    return response(
        200,
        {
            "service":
                "Cafe API",
            "region":
                os.environ.get(
                    "AWS_REGION"
                ),
            "runtime":
                "Python 3.12"
        }
    )
# --------------------
# ROUTER
# --------------------
def lambda_handler(event, context):
    method = (
        event["requestContext"]
        ["http"]["method"]
    )
    path = event["rawPath"]
    try:
        if method == "GET" and path == "/":
            return get_home()
        if method == "GET" and path == "/about":
            return get_about()
        if method == "GET" and path == "/contact":
            return get_contact()
        if method == "GET" and path == "/menu":
            return get_menu()
        if (
            method == "GET"
            and path.startswith(
                "/menu/"
            )
        ):
            item_id = path.split("/")[-1]
            return get_menu_item(
                item_id
            )
        if (
            method == "POST"
            and path == "/orders"
        ):
            return create_order(
                event
            )
        if (
            method == "GET"
            and path == "/orders"
        ):
            return list_orders()
        if (
            method == "GET"
            and path.startswith(
                "/orders/"
            )
        ):
            order_id = (
                path.split("/")[-1]
            )
            return get_order(
                order_id
            )
        if (
            method == "PUT"
            and "/status" in path
        ):
            order_id = (
                path.split("/")[2]
            )
            return update_order_status(
                order_id,
                event
            )
        if (
            method == "GET"
            and path == "/settings"
        ):
            return get_settings()
        if (
            method == "GET"
            and path == "/system-info"
        ):
            return get_system_info()
        return response(
            404,
            {"message": "Not found"}
        )
    except Exception as ex:
        return response(
            500,
            {
                "error": str(ex)
            }
        )
