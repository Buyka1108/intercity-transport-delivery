"""Intercity browser integration test."""

import argparse
import re
from pathlib import Path
from uuid import uuid4

from playwright.sync_api import sync_playwright, expect

parser = argparse.ArgumentParser()
parser.add_argument("--url", default="http://localhost:8080")
parser.add_argument(
    "--output", default="intercity-app/evidence/browser"
)
args = parser.parse_args()

out = Path(args.output)
out.mkdir(parents=True, exist_ok=True)

origin = "Туршилт УБ " + uuid4().hex[:8]
destination = "Туршилт Дархан"


def button(page, name):
    return page.locator("button").filter(
        has_text=re.compile(r"^\s*" + re.escape(name) + r"\s*$")
    )


def login(page, phone):
    page.goto(args.url)
    button(page, "Нэвтрэх").click()

    page.locator('input[name="phone"]').fill(phone)
    page.locator('input[name="password"]').fill("Demo1234")

    button(page, "Нэвтрэх").click()

    expect(button(page, "Зорчигч тээвэр")).to_be_visible()


with sync_playwright() as pw:
    browser = pw.chromium.launch()

    driver = browser.new_page(
        viewport={"width": 400, "height": 900}
    )
    passenger = browser.new_page(
        viewport={"width": 400, "height": 900}
    )

    errors = []

    for page in (driver, passenger):
        page.on("pageerror", lambda e: errors.append(str(e)))

    # 1. Жолооч аялал үүсгэх
    login(driver, "99000002")

    button(driver, "Жолоочийн горимд шилжих").click()
    button(driver, "+ Шинэ аялал үүсгэх").click()

    driver.locator('input[name="origin"]').fill(origin)
    driver.locator('input[name="destination"]').fill(destination)
    driver.locator('input[name="seats"]').fill("2")
    driver.locator('input[name="weight"]').fill("20")

    button(driver, "Аялал үүсгэх").click()

    expect(
        driver.get_by_text("Сул суудал: 2/2", exact=False).first
    ).to_be_visible()

    print("PASS: Driver created trip", flush=True)

    # 2. Зорчигч аялал хайх
    login(passenger, "99000001")

    button(passenger, "Зорчигч тээвэр").click()

    passenger.locator('input[name="origin"]').fill(origin)
    passenger.locator('input[name="destination"]').fill(destination)

    button(passenger, "Аялал хайх").click()

    trip = passenger.locator("button.action").filter(
        has_text=origin
    )

    expect(trip).to_have_count(1)
    trip.click()

    print("PASS: Passenger found trip", flush=True)

    # 3. Дайгдах хүсэлт илгээх
    button(passenger, "Дайгдах хүсэлт илгээх").click()
    button(passenger, "Хүсэлт илгээх").click()

    expect(
        passenger.get_by_text("Хүлээгдэж байна", exact=False).first
    ).to_be_visible()

    passenger.screenshot(
        path=str(out / "01-pending.png"), full_page=True
    )

    print("PASS: Passenger sent request", flush=True)

    # 4. Жолооч зөвшөөрөх
    button(driver, "Хүсэлтүүд").click()
    button(driver, "Дэлгэрэнгүй").first.click()
    button(driver, "Хүлээн авах").click()

    expect(
        driver.get_by_text("Баталгаажсан", exact=False).first
    ).to_be_visible()

    driver.screenshot(
        path=str(out / "02-driver-accepted.png"), full_page=True
    )

    print("PASS: Driver accepted request", flush=True)

    # 5. Зорчигч баталгаажсан төлөв харах
    button(passenger, "Төлөв шинэчлэх").click()

    expect(
        passenger.get_by_text("Баталгаажсан", exact=False).first
    ).to_be_visible()

    passenger.screenshot(
        path=str(out / "03-passenger-confirmed.png"), full_page=True
    )

    assert not errors, errors

    browser.close()

    print("Browser workflow PASS")