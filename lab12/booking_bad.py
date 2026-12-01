
def request_allowed(
    request_type,
    trip_status,
    route_matched,
    available_seats,
    passenger_count=0,
    available_weight=0,
    cargo_weight=0
):
    # Жолооч хүсэлт хүлээн авах боломжтой эсэх
    if trip_status != "OPEN":
        return False

    # Зорчих чиглэл тохирч байгаа эсэх
    if not route_matched:
        return False

    # Хүн дайх хүсэлт
    if request_type == "PASSENGER":
        return 0 < passenger_count <= available_seats

    # Бараа, эд зүйл дайх хүсэлт
    elif request_type == "CARGO":
        return 0 < cargo_weight <= available_weight

    # Буруу төрлийн хүсэлт
    return False
