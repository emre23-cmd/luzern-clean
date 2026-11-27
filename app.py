from datetime import datetime, time, timedelta, timezone
from html import escape
from urllib.parse import urlencode
from uuid import uuid4
from zoneinfo import ZoneInfo

from decimal import Decimal, ROUND_HALF_UP

import streamlit as st


st.set_page_config(page_title="Luzern Clean", page_icon="🌿", layout="wide")

SWISS_TIME = ZoneInfo("Europe/Zurich")
CLEANER_GROSS_CENTS = 3500
# Gross cleaner pay represents 82% of standard labour revenue.
CUSTOMER_HOURLY_CENTS = 4268
TERMS_VERSION = "Pilot proposal · 27 November 2026"


AREAS = {
    "Luzern": (47.0502, 8.3093),
    "Meggen": (47.0465, 8.3740),
    "Greppen": (47.0561, 8.4299),
    "Weggis": (47.0321, 8.4337),
    "Vitznau": (47.0106, 8.4839),
    "Küssnacht am Rigi": (47.0830, 8.4410),
}

REGULAR = "Regular home cleaning"
DEEP = "Deep cleaning"
MOVE_OUT = "Move-out cleaning"

SERVICES = {
    REGULAR: (2, 35, "Routine cleaning for kitchens, bathrooms, floors and surfaces."),
    DEEP: (3, 35, "Extra attention to buildup and hard-to-reach areas."),
    MOVE_OUT: (4, 35, "A thorough clean for an empty home before handover."),
}

EXTRAS = {
    "Bring cleaning supplies": 12,
    "Clean inside the oven": 25,
    "Clean inside the fridge": 20,
    "Interior windows (up to 4 accessible panes)": 25,
    "Ironing (up to 10 items)": 20,
    "Inside kitchen cupboards (empty)": 25,
    "Balcony sweep (up to 10 m²)": 15,
}

WEEKDAYS = (0, 1, 2, 3, 4)
MON_SAT = (*WEEKDAYS, 5)
EVERY_DAY = (*MON_SAT, 6)
DAY_NAMES = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
BOTH_PETS = ("Dogs", "Cats")
STATUSES = ("Requested", "Confirmed", "On the way", "In progress", "Completed")
ACTIVE = STATUSES[:-1]
DEMO_CARDS = {"Visa": "4242", "Mastercard": "4444"}

TEAM = [
    ("Emre", "Chief Executive Officer", "Company direction, strategy and business development."),
    ("Joel", "Head of Operations", "Service delivery, scheduling and cleaner onboarding."),
    ("Salma", "Head of Customer Experience", "Customer support, service feedback and issue resolution."),
    ("Akin", "Head of IT & Infrastructure", "Platform development, infrastructure and reliability."),
    ("Sardor", "Head of Marketing", "Brand strategy, marketing campaigns and customer acquisition."),
    ("Tapash", "Head of Partnerships & Growth", "Local partnerships, cleaner network growth and expansion."),
]


def cleaner(name, base, areas, services, languages, rating, jobs, premium, pets,
            days, hours, offer, bio):
    return {
        "name": name, "base": base, "areas": areas, "services": services,
        "languages": languages, "rating": rating, "jobs": jobs, "premium": premium,
        "pets": pets, "days": days, "hours": hours, "offer": offer, "bio": bio,
    }


# Offers are (discount %, earliest start hour, latest start hour).
CLEANERS = {
    "sofia": cleaner(
        "Sofia M.", "Luzern", ("Luzern", "Meggen", "Greppen"), (REGULAR, DEEP),
        ("English", "German", "Portuguese"), 4.9, 126, 0, BOTH_PETS,
        WEEKDAYS, (8, 18), (15, 11, 14),
        "Focuses on recurring home visits and detailed kitchen cleans.",
    ),
    "lea": cleaner(
        "Lea K.", "Weggis", ("Weggis", "Vitznau", "Greppen", "Meggen"), tuple(SERVICES),
        ("English", "German", "French"), 4.8, 94, 4, ("Cats",),
        MON_SAT, (8, 18), None,
        "Specialises in handover cleans around the lakeside communities.",
    ),
    "amina": cleaner(
        "Amina B.", "Küssnacht am Rigi", ("Küssnacht am Rigi", "Greppen", "Weggis", "Vitznau"),
        (REGULAR, DEEP), ("English", "German", "Arabic"), 4.9, 74, 2, BOTH_PETS,
        MON_SAT, (9, 18), (10, 13, 15),
        "Offers recurring visits and one-off deep cleans around Mount Rigi.",
    ),
    "daniel": cleaner(
        "Daniel R.", "Meggen", ("Luzern", "Meggen", "Küssnacht am Rigi"), (DEEP, MOVE_OUT),
        ("English", "German", "Spanish"), 4.8, 113, 5, ("Dogs",),
        WEEKDAYS, (8, 19), None,
        "Works on larger apartments and end-of-tenancy cleaning.",
    ),
    "elif": cleaner(
        "Elif A.", "Greppen", tuple(AREAS), tuple(SERVICES),
        ("English", "German", "Turkish"), 4.9, 82, 3, BOTH_PETS,
        MON_SAT, (8, 19), (10, 10, 12),
        "Handles regular visits and move-out cleans throughout the service area.",
    ),
    "maya": cleaner(
        "Maya L.", "Luzern", ("Luzern", "Meggen", "Küssnacht am Rigi"), (REGULAR, DEEP),
        ("English", "German", "Italian"), 4.9, 68, 1, BOTH_PETS,
        (1, 2, 3, 4, 5), (8, 18), (20, 9, 11),
        "Offers morning appointments and has experience in homes with pets.",
    ),
    "jonas": cleaner(
        "Jonas F.", "Küssnacht am Rigi", ("Küssnacht am Rigi", "Greppen", "Weggis", "Meggen"),
        tuple(SERVICES), ("English", "German"), 4.7, 57, -2, ("Dogs",),
        MON_SAT, (9, 19), (15, 13, 15),
        "Focuses on weekly cleaning and flexible afternoon visits.",
    ),
    "nina": cleaner(
        "Nina P.", "Vitznau", ("Vitznau", "Weggis", "Greppen"), (REGULAR, DEEP),
        ("English", "German", "French"), 4.8, 61, 2, ("Cats",),
        (3, 4, 5, 6), (9, 18), None,
        "Offers weekend bookings and detailed cleaning for smaller homes.",
    ),
    "samir": cleaner(
        "Samir H.", "Luzern", ("Luzern", "Meggen", "Greppen"), tuple(SERVICES),
        ("English", "German", "Arabic"), 4.9, 91, 4, BOTH_PETS,
        EVERY_DAY, (10, 20), (15, 15, 17),
        "Offers later appointments, deep cleans and apartment handovers.",
    ),
}

# Additional fictional profiles for the presentation catalogue.
for profile_id, name, base, languages, pets, days, hours in [
    ("maria", "Maria C.", "Luzern", ("English", "German", "Spanish"), BOTH_PETS, WEEKDAYS, (8, 17)),
    ("oliver", "Oliver S.", "Meggen", ("English", "German"), ("Dogs",), MON_SAT, (9, 18)),
    ("fatima", "Fatima E.", "Greppen", ("English", "French", "Arabic"), BOTH_PETS, WEEKDAYS, (8, 17)),
    ("lucas", "Lucas V.", "Weggis", ("English", "German", "Portuguese"), BOTH_PETS, (1, 3, 5), (10, 19)),
    ("anna", "Anna W.", "Vitznau", ("English", "German", "Polish"), ("Cats",), (0, 2, 4), (8, 16)),
    ("mehmet", "Mehmet D.", "Küssnacht am Rigi", ("English", "German", "Turkish"), BOTH_PETS, MON_SAT, (9, 18)),
    ("isabel", "Isabel T.", "Luzern", ("English", "Italian", "German"), ("Cats",), (0, 1, 2, 3), (8, 17)),
    ("noah", "Noah B.", "Meggen", ("English", "German", "French"), BOTH_PETS, (4, 5, 6), (11, 20)),
    ("priya", "Priya N.", "Weggis", ("English", "German", "Hindi"), BOTH_PETS, WEEKDAYS, (9, 17)),
    ("elena", "Elena G.", "Vitznau", ("English", "German", "Italian"), BOTH_PETS, (1, 3, 5), (9, 18)),
]:
    coverage = tuple(AREAS) if base in ("Luzern", "Meggen") else (
        base, "Greppen", "Weggis", "Vitznau"
    )
    CLEANERS[profile_id] = cleaner(
        name, base, tuple(dict.fromkeys(coverage)), tuple(SERVICES), languages,
        4.8, 0, 0, pets, days, hours, None,
        "Sample profile offering regular visits, deep cleaning and move-out cleaning.",
    )

state = st.session_state
state.setdefault("lc_orders", [])
state.setdefault("lc_favourites", set())
state.setdefault("lc_personal", {"name": "", "email": "", "phone": ""})
state.setdefault("lc_addresses", {})
state.setdefault("lc_cards", {})
state.setdefault("lc_preferences", {"language": "English", "reminders": True})
state.setdefault("lc_applications", [])
state.setdefault("lc_filter", {})
state.setdefault("lc_checkout_version", 0)
state.setdefault("lc_partnerships", [])
state.setdefault("lc_documents", {})
state.setdefault("lc_upload_version", 0)
state.setdefault("lc_household", {})
state.setdefault("lc_tickets", [])


def now():
    return datetime.now(SWISS_TIME)


def money(cents):
    return f"CHF {cents / 100:,.2f}"


def maps_url(action, **params):
    return f"https://www.google.com/maps/{action}/?{urlencode({'api': 1, **params})}"


def rate(person, service):
    return CUSTOMER_HOURLY_CENTS / 100


def discount_for(person, slot):
    offer = person["offer"]
    if slot is not None and offer and offer[1] <= slot.hour <= offer[2]:
        return offer[0]
    return 0


def order_total(order):
    if "total_cents" in order:
        return order["total_cents"]
    return round(order["total"] * 100)


def visit_label(order):
    return f"{order['starts']:%d.%m.%Y · %H:%M}–{order['ends']:%H:%M}"


def pet_label(person):
    return "Dogs & cats welcome" if person["pets"] == BOTH_PETS else f"{person['pets'][0]} welcome"


def slots_for(cleaner_id, day, hours):
    person = CLEANERS[cleaner_id]
    if day.weekday() not in person["days"]:
        return []

    opens, closes = person["hours"]
    current = now()
    booked = [
        order for order in state.lc_orders
        if order["cleaner"] == cleaner_id and order["status"] in ACTIVE
    ]
    slots = []
    for hour in range(opens, closes - hours + 1):
        starts = datetime.combine(day, time(hour), tzinfo=SWISS_TIME)
        ends = starts + timedelta(hours=hours)
        if starts > current and not any(
            starts < order["ends"] and ends > order["starts"] for order in booked
        ):
            slots.append(starts)
    return slots


def next_openings(cleaner_id, service):
    today = now().date()
    hours = SERVICES[service][0]
    slots = [
        slot for offset in range(7)
        for slot in slots_for(cleaner_id, today + timedelta(days=offset), hours)
    ]
    person = CLEANERS[cleaner_id]
    offer_slot = next((slot for slot in slots if discount_for(person, slot)), None)
    return (slots[0] if slots else None), offer_slot


def start_checkout(preferred_slot=None):
    state.lc_preferred_slot = preferred_slot
    state.lc_checkout_version += 1
    st.switch_page(CHECKOUT_PAGE)


def toggle_favourite(cleaner_id):
    if cleaner_id in state.lc_favourites:
        state.lc_favourites.remove(cleaner_id)
    else:
        state.lc_favourites.add(cleaner_id)


def cancellation_fee(order, timestamp=None):
    remaining = (order["starts"] - (timestamp or now())).total_seconds() / 3600
    fraction = 0 if remaining > 48 else (0.5 if remaining >= 24 else 1)
    base = order.get("quote", {}).get("gross", order_total(order))
    return round(base * fraction)


def set_status(order, status):
    if status == "Cancelled":
        order["cancellation_cents"] = cancellation_fee(order)
    if status == "In progress":
        order["clock_in"] = now()
    order["status"] = status
    order["history"].append((status, now()))


def calendar_file(order):
    def stamp(value):
        return value.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")

    return "\r\n".join([
        "BEGIN:VCALENDAR", "VERSION:2.0",
        "PRODID:-//Luzern Clean//Demo Bookings//EN",
        "BEGIN:VEVENT",
        f"UID:{order['id']}@luzern-clean.demo",
        f"DTSTAMP:{stamp(order['history'][0][1])}",
        f"DTSTART:{stamp(order['starts'])}",
        f"DTEND:{stamp(order['ends'])}",
        "SUMMARY:Luzern Clean demo visit",
        f"LOCATION:{order['area']}",
        "END:VEVENT", "END:VCALENDAR", "",
    ])


def hero(title, description):
    st.html(
        f'<section class="lc-hero"><h1>{escape(title)}</h1>'
        f'<p>{escape(description)}</p></section>'
    )


def identity(name, subtitle):
    initials = "".join(part[0] for part in name.split())[:2]
    st.html(
        f'<div class="lc-identity"><span>{escape(initials)}</span>'
        f'<div><strong>{escape(name)}</strong><small>{escape(subtitle)}</small></div></div>'
    )


def back(destination):
    st.page_link(destination, label=f"← {destination.title}")


def explore():
    hero("Where do you need cleaning?", "Find a local cleaner, compare rates and choose a time.")

    previous = state.lc_filter
    languages = ["Any", *sorted({lang for person in CLEANERS.values() for lang in person["languages"]})]
    pet_options = ["Any", "Dogs", "Cats", "Dogs & cats"]
    sort_options = ["Smart match", "Lowest hourly rate", "Soonest opening", "Top rated"]

    def select(label, options, name):
        options = list(options)
        saved = previous.get(name)
        index = options.index(saved) if saved in options else 0
        return st.selectbox(label, options, index=index, key=f"explore_{name}")

    address_options = {key: item for key, item in state.lc_addresses.items()}
    if address_options:
        saved_address = st.selectbox(
            "Use a saved address",
            [None, *address_options],
            format_func=lambda key: (
                f"{address_options[key]['label']} · {address_options[key]['area']}"
                if key else "Choose an area manually"
            ),
        )
    else:
        saved_address = None

    a, b, c, d = st.columns(4)
    with a:
        if saved_address:
            area = address_options[saved_address]["area"]
            st.text(f"Visit area · {area}")
        else:
            area = select("Visit area", AREAS, "area")
    with b:
        service = select("Service", SERVICES, "service")
    with c:
        pets = select("Pets at home", pet_options, "pets")
    with d:
        language = select("Cleaner language", languages, "language")

    st.caption(SERVICES[service][2])
    st.caption("Fixed cleaner gross pay CHF 35/h · Customer labour price CHF 42.68/h including platform administration.")

    a, b, c, d = st.columns([2, 1, 1, 1])
    with a:
        sort = select("Sort by", sort_options, "sort")
    with b:
        offers_only = st.toggle("Discount slots", value=previous.get("offers_only", False))
    with c:
        favourites_only = st.toggle("Favourites", value=previous.get("favourites_only", False))
    with d:
        st.page_link(MAP_PAGE, label="Service Map", icon=":material/map:")

    state.lc_filter = {
        "area": area, "service": service, "pets": pets, "language": language,
        "sort": sort, "offers_only": offers_only, "favourites_only": favourites_only,
    }

    required_pets = {
        "Any": set(), "Dogs": {"Dogs"}, "Cats": {"Cats"}, "Dogs & cats": set(BOTH_PETS),
    }[pets]
    results = []
    for key, person in CLEANERS.items():
        if (
            area not in person["areas"] or service not in person["services"]
            or (language != "Any" and language not in person["languages"])
            or not required_pets.issubset(person["pets"])
            or (favourites_only and key not in state.lc_favourites)
        ):
            continue
        first, offer = next_openings(key, service)
        if not offers_only or offer:
            results.append((key, person, first, offer))

    last = datetime.max.replace(tzinfo=SWISS_TIME)
    rankings = {
        "Smart match": lambda row: (
            row[2] is None, row[3] is None, -row[1]["rating"], -row[1]["jobs"]
        ),
        "Lowest hourly rate": lambda row: rate(row[1], service),
        "Soonest opening": lambda row: row[2] or last,
        "Top rated": lambda row: (-row[1]["rating"], -row[1]["jobs"]),
    }
    results.sort(key=rankings[sort])

    st.subheader(f"{len(results)} matching cleaners")
    if not results:
        st.info("Try another municipality, service or filter.")
        return

    for offset in range(0, len(results), 3):
        columns = st.columns(3)
        for column, (key, person, first, offer) in zip(columns, results[offset:offset + 3]):
            with column, st.container(border=True):
                identity(person["name"], person["base"])
                st.write(f"**★ {person['rating']:.1f}** · {person['jobs']} demo jobs")
                st.write(f"**CHF {rate(person, service):.2f}/hr**")
                st.caption(f"{pet_label(person)} · " + ", ".join(person["languages"]))
                if first:
                    st.caption(f"Next opening · {first:%a %d.%m at %H:%M}")
                if offer:
                    st.html(
                        f'<span class="lc-offer">Save {discount_for(person, offer)}% on admin '
                        f'· {offer:%a %d.%m at %H:%M}</span>'
                    )
                if st.button("View profile", key=f"profile_{key}", width="stretch"):
                    state.lc_choice = {"cleaner": key, "area": area, "service": service}
                    state.lc_preferred_slot = offer if offers_only else first
                    state.lc_preferred_address = saved_address
                    st.switch_page(PROFILE_PAGE)
                st.button(
                    "♥ Saved" if key in state.lc_favourites else "♡ Save",
                    key=f"save_{key}", on_click=toggle_favourite, args=(key,),
                )


def service_map():
    hero("Service Map", "Explore service coverage around Lucerne and the Rigi lakeside.")
    areas = list(AREAS)
    selected = state.lc_filter.get("area", areas[0])
    left, right = st.columns([1, 2], gap="large")

    with left:
        area = st.selectbox("Municipality", areas, index=areas.index(selected), key="map_area")
        service = st.selectbox("Service", list(SERVICES), key="map_service")
        matches = [
            (key, person) for key, person in CLEANERS.items()
            if area in person["areas"] and service in person["services"]
        ]
        st.metric("Matching demo cleaners", len(matches))
        st.link_button(
            "Open area in Google Maps",
            maps_url("search", query=f"{area}, Switzerland"),
            width="stretch",
        )
        for key, person in matches:
            with st.container(border=True):
                identity(person["name"], f"Based in {person['base']}")
                if st.button("View profile", key=f"map_profile_{key}"):
                    state.lc_choice = {"cleaner": key, "area": area, "service": service}
                    state.lc_preferred_slot = None
                    state.lc_preferred_address = None
                    st.switch_page(PROFILE_PAGE)

    with right:
        places = list(dict.fromkeys([area, *(person["base"] for _, person in matches)]))
        st.map(
            {
                "latitude": [AREAS[place][0] for place in places],
                "longitude": [AREAS[place][1] for place in places],
                "pin": ["#1b6247" if place == area else "#d07c44" for place in places],
            },
            latitude="latitude", longitude="longitude", color="pin", size=240, height=480,
        )
        st.caption("Green · Selected municipality. Orange · Approximate cleaner base towns.")


def profile():
    back(EXPLORE_PAGE)
    choice = state.get("lc_choice")
    if not choice:
        st.info("Choose a cleaner from Explore or Service Map.")
        return

    key, area, service = choice["cleaner"], choice["area"], choice["service"]
    person = CLEANERS[key]
    first, offer = next_openings(key, service)
    left, right = st.columns([3, 2], gap="large")

    with left:
        st.title(person["name"])
        st.write(f"**★ {person['rating']:.1f}** · {person['jobs']} demo jobs · Based in {person['base']}")
        st.write(person["bio"])
        st.write(f"**Pet policy** · {pet_label(person)}")
        st.write("**Languages** · " + ", ".join(person["languages"]))
        st.write("**Services** · " + ", ".join(person["services"]))
        st.write("**Coverage** · " + ", ".join(person["areas"]))
        opens, closes = person["hours"]
        days = ", ".join(DAY_NAMES[day] for day in person["days"])
        st.write(f"**Working hours** · {days} · {opens:02d}:00–{closes:02d}:00")
        if person["offer"]:
            percent, first_hour, last_hour = person["offer"]
            st.success(
                f"Save {percent}% on the platform administration fee for visits starting between "
                f"{first_hour:02d}:00 and {last_hour:02d}:00 on working days."
            )

    with right, st.container(border=True):
        st.subheader(service)
        st.write(f"Visit area · {area}")
        st.metric("Customer labour rate", "CHF 42.68/h")
        st.caption("Cleaner gross pay CHF 35/h + platform administration CHF 7.68/h.")
        st.page_link(TERMS_PAGE, label="View pricing and pilot terms")
        if first:
            st.caption(f"Next opening · {first:%a %d.%m at %H:%M}")
        if st.button("Choose date & extras", type="primary", width="stretch"):
            start_checkout(state.get("lc_preferred_slot") or first)
        if offer and st.button(f"Use discount slot · {offer:%d.%m %H:%M}", width="stretch"):
            start_checkout(offer)
        st.link_button(
            "Directions in Google Maps",
            maps_url(
                "dir", origin=f"{person['base']}, Switzerland",
                destination=f"{area}, Switzerland", travelmode="driving",
            ),
        )


def checkout():
    back(PROFILE_PAGE)
    choice = state.get("lc_choice")
    if not choice:
        st.info("Choose a cleaner first.")
        return
    key, service, area = choice["cleaner"], choice["service"], choice["area"]
    person = CLEANERS[key]
    today = now().date()
    first, _ = next_openings(key, service)
    preferred = state.get("lc_preferred_slot")
    default_day = first.date() if first else today + timedelta(days=1)
    if preferred and today <= preferred.date() <= today + timedelta(days=90):
        default_day = preferred.date()
    version = state.lc_checkout_version
    st.title("Review your visit")
    st.write(f"{service} with **{person['name']}** in {area}")
    detail, summary = st.columns([3, 2], gap="large")
    with detail:
        hours = st.slider("Estimated hours", SERVICES[service][0], 8,
                          SERVICES[service][0], key=f"hours_{version}")
        extras = st.multiselect("Additional services", list(EXTRAS),
            format_func=lambda item: f"{item} (+CHF {EXTRAS[item]})")
        st.caption("Extras have fixed charges. Their tasks must fit inside the agreed visit duration. Any extra time requires agreement.")
        day = st.date_input("Visit date", value=default_day, min_value=today,
                            max_value=today + timedelta(days=90), key=f"day_{version}")
        slots = slots_for(key, day, hours)
        starts = st.selectbox("Start time · Swiss local time", slots,
            index=slots.index(preferred) if preferred in slots else (0 if slots else None),
            format_func=lambda slot: f"{slot:%H:%M}", placeholder="No openings",
            key=f"slot_{version}_{day}_{hours}")
        addresses = {
            address_id: item["label"] for address_id, item in state.lc_addresses.items()
            if item["area"] == area
        }
        address = st.selectbox("Address", [None, *addresses],
            format_func=lambda value: addresses.get(value, f"{area} · demo location"))
        card = st.selectbox("Payment method", [None, *state.lc_cards],
            format_func=lambda value: state.lc_cards.get(value, "Pay after service · demo"))
        rooms = st.number_input("Number of rooms", min_value=1, max_value=20, value=3)
        size = st.number_input("Home size (m²)", min_value=10, max_value=1000, value=80)
        pets = st.multiselect("Pets at home", ["Dogs", "Cats"])
        instructions = st.text_area("Access instructions / special requests", max_chars=500)
        materials = st.multiselect("Materials available at home",
            ["Vacuum cleaner", "Mop", "Microfibre cloths", "General cleaner", "Gloves"])
        st.page_link(VERIFICATION_PAGE, label="Household onboarding and document checklist")
        st.page_link(TERMS_PAGE, label="Read pilot terms and cancellation rules")
        agreed = st.checkbox("I accept the pilot terms and the displayed estimate.")

    percent = discount_for(person, starts)
    bonus_rate, supply, urgent = capacity_bonus(area, service, starts, hours)
    quote = quote_price(hours * 60, extras, percent, bonus_rate)
    with summary, st.container(border=True):
        st.subheader("Transparent price")
        st.write(f"Cleaner gross pay · {money(quote['gross'])}")
        st.write(f"Platform administration · {money(quote['platform'])}")
        if quote["discount"]:
            st.success(f"Platform-funded offer · −{money(quote['discount'])}")
        if bonus_rate:
            st.success(f"Cleaner incentive · +{money(quote['bonus'])}, funded by the platform")
            st.caption(f"{supply} available cleaners for this slot. Short notice: {'yes' if urgent else 'no'}.")
        for extra in extras:
            st.write(f"{extra} · {money(EXTRAS[extra] * 100)}")
        st.metric("Estimated customer total", money(quote["total"]))
        st.caption("CHF 35/hour gross pay stays fixed. Incentives and discounts come from the platform budget. Payroll deductions and employer contributions need a separate launch calculation.")
        submitted = st.button("Request booking", type="primary", width="stretch",
                              disabled=starts is None or not agreed)
    if submitted:
        if starts not in slots_for(key, day, hours):
            st.error("Please choose another start time.")
            return
        if not set(pets).issubset(person["pets"]):
            st.error("This cleaner's pet preferences do not match your home.")
            return
        order = {
            **choice, "id": uuid4().hex[:8].upper(), "starts": starts,
            "ends": starts + timedelta(hours=hours),
            "total_cents": quote["total"], "discount_cents": quote["discount"],
            "extras": list(extras), "address": addresses.get(address, area),
            "payment": state.lc_cards.get(card, "Pay after service · demo"),
            "status": "Requested", "history": [("Requested", now())],
            "terms_version": TERMS_VERSION, "accepted_at": now(),
            "quote": quote, "offer_percent": percent, "bonus_rate": bonus_rate,
            "capacity_at_booking": supply, "estimated_minutes": hours * 60,
            "home": {"rooms": rooms, "size": size, "pets": pets,
                     "instructions": instructions, "materials": materials},
        }
        state.lc_orders.append(order)
        state.lc_order_id = order["id"]
        st.switch_page(DETAIL_PAGE)


def bookings():
    st.title("Bookings")
    completed = [order for order in state.lc_orders if order["status"] == "Completed"]
    a, b, c = st.columns(3)
    a.metric("Total requests", len(state.lc_orders))
    b.metric("Completed services", len(completed))
    c.metric("Total spent · demo", money(sum(order_total(order) for order in completed)))

    groups = {"Upcoming": ACTIVE, "Past services": ("Completed",), "Cancelled": ("Cancelled",)}
    group = st.segmented_control("Booking history", list(groups), default="Upcoming") or "Upcoming"
    results = [order for order in state.lc_orders if order["status"] in groups[group]]
    if not results:
        st.info("No bookings in this section yet.")
        st.page_link(EXPLORE_PAGE, label="Find a cleaner")

    for order in sorted(results, key=lambda item: item["starts"], reverse=group != "Upcoming"):
        with st.container(border=True):
            left, right = st.columns([3, 1])
            with left:
                st.write(f"**{order['service']} · {CLEANERS[order['cleaner']]['name']}**")
                st.write(f"{order['area']} · {visit_label(order)}")
                st.caption(f"{order['status']} · Reference {order['id']}")
            with right:
                st.write(f"**{money(order_total(order))}**")
                if st.button("View details", key=f"view_{order['id']}", width="stretch"):
                    state.lc_order_id = order["id"]
                    st.switch_page(DETAIL_PAGE)


def booking_detail():
    back(BOOKINGS_PAGE)
    order = next(
        (item for item in state.lc_orders if item["id"] == state.get("lc_order_id")), None
    )
    if order is None:
        st.info("Open a booking from your booking history.")
        return

    status = order["status"]
    st.title(order["service"])
    st.write(f"With **{CLEANERS[order['cleaner']]['name']}** · {visit_label(order)}")
    left, right = st.columns(2, gap="large")

    with left, st.container(border=True):
        st.subheader("Visit details")
        location = order["area"]
        if order["address"] != location:
            location = f"{order['address']} · {location}"
        st.text(location)
        st.write(f"**{money(order_total(order))}** · {order['payment']}")
        if order.get("discount_cents"):
            st.caption(f"Discount applied · {money(order['discount_cents'])}")
        if order["extras"]:
            st.caption("Extras · " + ", ".join(order["extras"]))
        st.caption(f"Reference · {order['id']}")
        if status in ACTIVE:
            st.download_button(
                "Add to calendar (.ics)", calendar_file(order),
                file_name=f"luzern-clean-{order['id'].lower()}.ics", mime="text/calendar",
            )

    with right, st.container(border=True):
        st.subheader(status)
        if status in STATUSES:
            step = STATUSES.index(status)
            st.progress((step + 1) / len(STATUSES))
            if status in ACTIVE and status != "In progress":
                following = STATUSES[step + 1]
                st.button(
                    f"Demo · mark as {following.lower()}",
                    on_click=set_status, args=(order, following),
                )
        if status == "In progress":
            st.caption("Clock-in recorded. Demo clock-out uses agreed minutes below.")
            minutes = st.number_input("Agreed billable minutes", min_value=1, max_value=480,
                value=order.get("estimated_minutes", 120), key=f"minutes_{order['id']}")
            extra_time = minutes > order.get("estimated_minutes", 120)
            approved = st.checkbox("Household agrees to the additional time",
                key=f"overtime_{order['id']}") if extra_time else True
            if st.button("Clock out and finalise demo", disabled=not approved):
                final = quote_price(minutes, order["extras"], order.get("offer_percent", 0),
                                    order.get("bonus_rate", 0))
                order["total_cents"] = final["total"]
                order["actual_minutes"] = minutes
                order["final_quote"] = final
                order["clock_out"] = now()
                set_status(order, "Completed")
                st.rerun()
        if status in ("Requested", "Confirmed"):
            st.caption(f"Cancellation compensation now: {money(cancellation_fee(order))}, fully allocated to cleaner.")
            st.button("Cancel booking", on_click=set_status, args=(order, "Cancelled"))
        if status == "Cancelled":
            st.caption(f"Cancellation compensation · {money(order.get('cancellation_cents', 0))}")
        if status == "Completed" and "final_quote" in order:
            final = order["final_quote"]
            st.write(f"Recorded time · {order['actual_minutes']} minutes")
            st.write(f"Cleaner gross + incentive · {money(final['gross'] + final['bonus'])}")
            st.download_button("Download visit summary", settlement_text(order),
                file_name=f"visit-{order['id']}.txt", mime="text/plain")
        if status in ("Completed", "Cancelled") and st.button("Book again", type="primary"):
            state.lc_choice = {key: order[key] for key in ("cleaner", "area", "service")}
            state.lc_preferred_address = None
            start_checkout()
        with st.expander("Status history"):
            for event, timestamp in reversed(order["history"]):
                st.write(f"**{event}** · {timestamp:%d.%m.%Y %H:%M}")

    if status == "Completed":
        st.subheader("Rate your visit")
        with st.form(f"feedback_{order['id']}"):
            score = st.slider("Stars", 1, 5, value=order.get("review_rating", 5))
            note = st.text_area("Private feedback", order.get("review_note", ""), max_chars=400)
            if st.form_submit_button("Save feedback"):
                order["review_rating"] = score
                order["review_note"] = note.strip()
                st.success("Feedback saved for this session.")


def account():
    st.title("Account")
    if state.lc_personal["name"]:
        st.text(state.lc_personal["name"])
    for label, description, page in [
        ("Personal info", "Name, email and phone", PERSONAL_PAGE),
        ("Saved addresses", f"{len(state.lc_addresses)} saved", ADDRESSES_PAGE),
        ("Payment methods", f"{len(state.lc_cards)} demo cards", PAYMENTS_PAGE),
        ("Account settings", "Language and reminder preferences", SETTINGS_PAGE),
        ("Household onboarding", "Sample identity and record checklist", VERIFICATION_PAGE),
        ("Terms & Privacy", "Pricing, cancellations and support", TERMS_PAGE),
    ]:
        with st.container(border=True):
            st.page_link(page, label=label)
            st.caption(description)


def personal():
    back(ACCOUNT_PAGE)
    st.title("Personal info")
    st.caption("Use sample details in this demo.")
    current = state.lc_personal
    with st.form("personal"):
        name = st.text_input("Full name", current["name"], max_chars=80)
        email = st.text_input("Email", current["email"], max_chars=120)
        phone = st.text_input("Phone", current["phone"], max_chars=30)
        if st.form_submit_button("Save changes", type="primary"):
            email = email.strip()
            local, separator, domain = email.partition("@")
            if email and (not separator or not local or "." not in domain or any(c.isspace() for c in email)):
                st.error("Enter an email such as name@example.com.")
            else:
                state.lc_personal = {"name": name.strip(), "email": email, "phone": phone.strip()}
                st.success("Personal info saved for this session.")


def addresses():
    back(ACCOUNT_PAGE)
    st.title("Saved addresses")
    st.caption("Save a label such as Home or Office and a municipality.")
    for key, item in list(state.lc_addresses.items()):
        with st.container(border=True):
            st.text(f"{item['label']} · {item['area']}")
            if st.button("Remove", key=f"remove_address_{key}"):
                del state.lc_addresses[key]
                st.rerun()

    with st.form("add_address"):
        label = st.text_input("Address label", max_chars=50)
        area = st.selectbox("Municipality", list(AREAS))
        if st.form_submit_button("Add address", type="primary"):
            if label.strip():
                state.lc_addresses[uuid4().hex] = {"label": label.strip(), "area": area}
                st.rerun()
            st.error("Enter an address label.")


def payments():
    back(ACCOUNT_PAGE)
    st.title("Payment methods")
    st.caption("Choose a sample card for this demo.")
    for brand, label in list(state.lc_cards.items()):
        with st.container(border=True):
            st.write(label)
            if st.button("Remove", key=f"remove_card_{brand}"):
                del state.lc_cards[brand]
                st.rerun()

    available = [brand for brand in DEMO_CARDS if brand not in state.lc_cards]
    if available:
        with st.form("add_card"):
            brand = st.selectbox("Sample card", available)
            if st.form_submit_button("Add payment method", type="primary"):
                state.lc_cards[brand] = f"{brand} ···· {DEMO_CARDS[brand]}"
                st.rerun()


def settings():
    back(ACCOUNT_PAGE)
    st.title("Account settings")
    st.caption("The demo stores your preferences for this session. The interface is in English.")
    languages = ["English", "Deutsch", "Türkçe"]
    with st.form("settings"):
        language = st.selectbox(
            "Preferred language", languages,
            index=languages.index(state.lc_preferences["language"]),
        )
        reminders = st.toggle("Booking reminders", value=state.lc_preferences["reminders"])
        if st.form_submit_button("Save settings", type="primary"):
            state.lc_preferences = {"language": language, "reminders": reminders}
            st.success("Preferences saved.")


def about():
    hero(
        "About Luzern Clean",
        "A local platform for finding and booking home cleaning around Lucerne.",
    )

    left, right = st.columns(2, gap="large")
    with left, st.container(border=True):
        st.subheader("Our mission")
        st.write(
            "Make home cleaning easier to arrange by connecting households with local "
            "cleaners through clear pricing, service details and flexible scheduling."
        )
    with right, st.container(border=True):
        st.subheader("Our vision")
        st.write(
            "Build a trusted regional platform where households can book repeat visits "
            "with confidence and cleaners can grow a local client base with households as employers and the platform supporting administration."
        )

    st.subheader("Leadership team")
    for offset in range(0, len(TEAM), 3):
        for column, (name, role, description) in zip(st.columns(3), TEAM[offset:offset + 3]):
            with column, st.container(border=True):
                identity(name, role)
                st.write(description)

    st.subheader("How we work")
    principles = [
        ("Transparent pricing", "Review hours, extras and applicable offers before booking."),
        ("Local coverage", "Choose cleaners by municipality, services, languages and pet policy."),
        ("Consistent service", "Our proposed onboarding uses service standards and a practical assessment."),
    ]
    for column, (title, description) in zip(st.columns(3), principles):
        with column, st.container(border=True):
            st.markdown(f"**{title}**")
            st.write(description)

    with st.expander("Frequently asked questions"):
        st.markdown("**Where is the platform designed to operate?**")
        st.write(", ".join(AREAS) + ".")
        st.markdown("**How are discounts calculated?**")
        st.write("Eligible start times reduce only the platform fee. Cleaner gross pay remains CHF 35/hour. Extras have fixed prices.")
        st.markdown("**Can I apply to join the cleaner network?**")
        st.write("Yes. The demo application lets you choose the areas and services you would offer.")

    left, right = st.columns(2)
    with left:
        st.page_link(MAP_PAGE, label="See service coverage", icon=":material/map:")
    with right:
        st.page_link(JOIN_PAGE, label="Become a cleaner", icon=":material/person_add:")


def become_cleaner():
    hero("Become a platform-approved cleaner", "Build your local schedule with clear pay and a community behind you.")
    a, b, c = st.columns(3)
    a.metric("Fixed gross pay", "CHF 35/hour")
    b.metric("Low-supply incentive", "Up to CHF 8/hour")
    c.metric("Sample profiles", len(CLEANERS))
    left, right = st.columns([2, 3], gap="large")
    with left:
        st.subheader("Application to approval")
        for title, description in [
            ("Application", "Experience, references, service areas and availability."),
            ("Document review", "Identity, work eligibility, criminal record and debt extract."),
            ("Online interview", "Languages, pet preferences, safety and service scope."),
            ("Practical assessment", "Cleaning checklist and product use workshop."),
            ("Platform approval", "A human reviews the application before any profile goes live."),
        ]:
            with st.container(border=True):
                st.write(f"**{title}**")
                st.write(description)
        st.caption("Approval in this prototype is a proposed internal process, not a government qualification.")
        st.page_link(TERMS_PAGE, label="Cleaner terms and data handling")
    with right, st.container(border=True):
        version = state.lc_upload_version
        st.caption("Upload blank/sample PDFs or images only. Files are checked in memory and discarded after submission.")
        with st.form(f"application_{version}"):
            name = st.text_input("Full name", max_chars=80)
            email = st.text_input("Email", max_chars=120)
            phone = st.text_input("Phone", max_chars=30)
            experience = st.selectbox("Cleaning experience", ["New", "Under 1 year", "1–3 years", "4+ years"])
            areas = st.multiselect("Service areas", list(AREAS))
            services = st.multiselect("Services offered", list(SERVICES))
            languages = st.multiselect("Languages", ["English", "German", "French", "Italian", "Turkish", "Arabic", "Portuguese", "Spanish", "Other"])
            days = st.multiselect("Available days", list(DAY_NAMES))
            pets = st.multiselect("Pets you can work around", ["Dogs", "Cats"])
            references = st.text_area("Experience and references · sample details", max_chars=500)
            st.subheader("Onboarding documents")
            uploads = {
                label: st.file_uploader(label, type=["pdf", "png", "jpg", "jpeg"],
                    key=f"application_{version}_{index}")
                for index, label in enumerate(DOCUMENTS)
            }
            consent = st.checkbox("I accept the pilot terms and consent to this sample document check.")
            submitted = st.form_submit_button("Submit sample application", type="primary")
        if submitted:
            error = document_error(uploads)
            if not name.strip() or not valid_email(email) or not areas or not services or not days or not languages:
                st.error("Complete your name, valid email, areas, services, languages and days.")
            elif not consent:
                st.error("Accept the pilot terms before submitting.")
            elif error:
                st.error(error)
            elif any(item["email"].casefold() == email.strip().casefold() for item in state.lc_applications):
                st.info("An application already exists for this email in this session.")
            else:
                ref = f"LC-{uuid4().hex[:6].upper()}"
                state.lc_applications.append({
                    "reference": ref, "name": name.strip(), "email": email.strip(),
                    "phone": phone.strip(), "areas": areas, "services": services,
                    "languages": languages, "days": days, "pets": pets,
                    "experience": experience, "references": references,
                    "documents": document_metadata(uploads), "status": "Pending human review",
                    "terms_version": TERMS_VERSION, "submitted": now(),
                })
                state.lc_application_notice = ref
                state.lc_upload_version += 1
                st.rerun()
        if state.get("lc_application_notice"):
            st.success(f"Application saved · {state.lc_application_notice} · Pending human review")
    with st.expander("My application in this session"):
        for item in reversed(state.lc_applications):
            st.text(f"{item['name']} · {item['reference']} · {item.get('status', 'Pending review')}")
            for doc in item.get("documents", []):
                st.caption(f"{doc['type']} · {doc['size']} bytes · Received for sample check")




DOCUMENTS = (
    "ID or passport · sample",
    "Work eligibility document · sample",
    "Criminal record extract · sample",
    "Debt collection extract · sample",
)


def valid_email(email):
    local, separator, domain = email.strip().partition("@")
    return bool(separator and local and "." in domain and
                not any(char.isspace() for char in email) and "@" not in domain)


def document_error(uploads):
    for label, uploaded in uploads.items():
        if uploaded is None:
            return f"Please attach a sample file for {label}."
        if uploaded.size > 5 * 1024 * 1024:
            return f"{label}: maximum file size is 5 MB."
        signature = uploaded.getvalue()[:8]
        if not (
            signature.startswith(b"%PDF-")
            or signature.startswith(b"\x89PNG\r\n\x1a\n")
            or signature.startswith(b"\xff\xd8\xff")
        ):
            return f"{label}: attach a valid sample PDF, PNG or JPEG."
    return None


def document_metadata(uploads):
    # Never retain document contents, filenames or identity numbers.
    return [{"type": label, "size": uploaded.size} for label, uploaded in uploads.items()]


def quote_price(minutes, extras, percent=0, bonus_rate=0):
    def prorate(hourly_cents):
        return int((Decimal(minutes) * Decimal(hourly_cents) / Decimal(60))
                   .quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    gross = prorate(CLEANER_GROSS_CENTS)
    labour = prorate(CUSTOMER_HOURLY_CENTS)
    platform = labour - gross
    # Discounts apply only to the platform/admin portion.
    discount = platform * percent // 100
    bonus = prorate(bonus_rate)
    additions = sum(EXTRAS[item] * 100 for item in extras)
    return {
        "gross": gross, "platform": platform, "discount": discount,
        "bonus": bonus, "extras": additions, "total": labour - discount + additions,
        "platform_after_promotion": platform - discount - bonus,
    }


def capacity_bonus(area, service, starts, hours):
    if starts is None:
        return 0, 0, False
    count = sum(
        area in person["areas"] and service in person["services"]
        and starts in slots_for(key, starts.date(), hours)
        for key, person in CLEANERS.items()
    )
    urgent = 0 < (starts - now()).total_seconds() <= 24 * 3600
    # Platform-funded pilot policy. Customer price does not surge.
    bonus_cents = (500 if count <= 3 else 0) + (300 if urgent else 0)
    return bonus_cents, count, urgent


def settlement_text(order):
    final = order["final_quote"]
    return "\n".join([
        "LUZERN CLEAN · DEMO VISIT SUMMARY",
        f"Reference: {order['id']}",
        f"Service: {order['service']}",
        f"Visit: {visit_label(order)}",
        f"Billable minutes: {order['actual_minutes']}",
        f"Cleaner gross pay: {money(final['gross'])}",
        f"Platform-funded incentive: {money(final['bonus'])}",
        f"Platform administration: {money(final['platform'])}",
        f"Customer offer: -{money(final['discount'])}",
        f"Additional services: {money(final['extras'])}",
        f"Customer total: {money(final['total'])}",
        "Prototype calculation only. No payment or payroll has been executed.",
    ])


def household_verification():
    back(ACCOUNT_PAGE)
    hero("Household onboarding", "A clear home profile helps both sides prepare for the visit.")
    st.caption("Sample files only. The prototype keeps document type and size, and discards file contents after submission.")
    version = state.lc_upload_version
    labels = [DOCUMENTS[0], DOCUMENTS[2], DOCUMENTS[3]]
    with st.form(f"household_{version}"):
        label = st.text_input("Household label", value=state.lc_household.get("label", ""), max_chars=60)
        area = st.selectbox("Municipality", list(AREAS))
        materials = st.multiselect("Available cleaning materials",
            ["Vacuum cleaner", "Mop", "Gloves", "Microfibre cloths", "General cleaner"])
        uploads = {
            name: st.file_uploader(name, type=["pdf", "png", "jpg", "jpeg"],
                key=f"household_{version}_{index}")
            for index, name in enumerate(labels)
        }
        consent = st.checkbox("I accept the pilot terms and consent to the sample document check.")
        submitted = st.form_submit_button("Save household onboarding", type="primary")
    if submitted:
        error = document_error(uploads)
        if not label.strip() or not consent:
            st.error("Enter a household label and accept the pilot terms.")
        elif error:
            st.error(error)
        else:
            state.lc_household = {
                "label": label.strip(), "area": area, "materials": materials,
                "documents": document_metadata(uploads),
                "status": "Pending human review", "submitted": now(),
            }
            state.lc_upload_version += 1
            st.rerun()
    if state.lc_household:
        st.success("Sample onboarding saved · Pending human review")
        st.text(state.lc_household["label"])
        if st.button("Delete household sample record"):
            state.lc_household = {}
            st.rerun()


def partnerships():
    hero("Local business. Shared value.", "Connect households, cleaners and local organisations around Lucerne.")
    st.caption("Partnership opportunities below are proposals. No company affiliation or signed partnership is claimed.")
    offerings = [
        ("Property managers", "Move-in and move-out referrals, tenant information and coordinated handover requests."),
        ("Local employers", "Employee cleaning benefits, referral programmes and pilot participation."),
        ("Cleaning agencies", "Mutual referrals and overflow jobs when schedules are full."),
        ("Product brands", "Optional sponsored workshops, product trials and shared learning."),
        ("Payroll & insurance providers", "Explore administrative support and suitable cover before launch."),
        ("Community organisations", "Connect student, local and expat communities with cleaner training and outreach."),
    ]
    for offset in range(0, len(offerings), 3):
        for col, (title, text) in zip(st.columns(3), offerings[offset:offset + 3]):
            with col, st.container(border=True):
                st.subheader(title)
                st.write(text)
    st.subheader("Propose a local partnership")
    with st.form("partner"):
        company = st.text_input("Organisation", max_chars=100)
        name = st.text_input("Contact name", max_chars=80)
        email = st.text_input("Work email", max_chars=120)
        kind = st.selectbox("Partnership type", [item[0] for item in offerings])
        area = st.selectbox("Primary municipality", list(AREAS))
        volume = st.selectbox("Expected monthly visits", ["Exploring", "1–5", "6–20", "21+"])
        idea = st.text_area("What could we build together?", max_chars=800)
        consent = st.checkbox("I agree to save this sample inquiry for this session.")
        sent = st.form_submit_button("Save partnership inquiry", type="primary")
    if sent:
        if not company.strip() or not name.strip() or not valid_email(email) or not idea.strip() or not consent:
            st.error("Complete the organisation, contact, email, proposal and consent.")
        else:
            ref = "B2B-" + uuid4().hex[:6].upper()
            state.lc_partnerships.append({
                "reference": ref, "company": company.strip(), "name": name.strip(),
                "email": email.strip(), "type": kind, "area": area,
                "volume": volume, "idea": idea.strip(),
            })
            st.success(f"Sample inquiry saved · {ref}. No message has been sent.")
    with st.expander("My inquiries in this session"):
        for inquiry in state.lc_partnerships:
            st.text(f"{inquiry['company']} · {inquiry['type']} · {inquiry['reference']}")


def community():
    hero("Cleaner Community", "Share capacity, learn together and make local work easier to organise.")
    training, incentives, pilot = st.tabs(["Learning & support", "Supply incentives", "Pilot dashboard"])
    with training:
        for title, content in [
            ("Cleaner circle", "If a cleaner cannot cover a visit, operations can help request an approved replacement. A customer confirms the replacement first."),
            ("Shared knowledge", "Proposed workshops cover cleaning techniques, safe product use and customer communication."),
            ("Brand-supported learning", "Potential product partners can sponsor optional training. Participation does not require a purchase."),
            ("Local first", "Match work within nearby municipalities to reduce avoidable travel. Environmental outcomes need measurement during the pilot."),
        ]:
            with st.container(border=True):
                st.subheader(title)
                st.write(content)
    with incentives:
        st.write("The hourly cleaner gross rate is fixed at CHF 35. Eligible incentives are shown before a booking is accepted.")
        a, b = st.columns(2)
        with a:
            area = st.selectbox("Area", list(AREAS), key="incentive_area")
            service = st.selectbox("Service", list(SERVICES), key="incentive_service")
            hours = st.slider("Visit hours", SERVICES[service][0], 8, SERVICES[service][0])
        with b:
            day = st.date_input("Date", min_value=now().date(), value=now().date() + timedelta(days=1))
            hour = st.selectbox("Start hour", list(range(8, 21 - hours)))
        starts = datetime.combine(day, time(hour), tzinfo=SWISS_TIME)
        bonus, count, urgent = capacity_bonus(area, service, starts, hours)
        if starts <= now():
            st.info("Select a future time to inspect capacity.")
        else:
            a, b, c = st.columns(3)
            a.metric("Available sample cleaners", count)
            b.metric("Low-supply threshold", "3 or fewer")
            c.metric("Cleaner bonus", f"{money(bonus)}/hour")
            st.caption("Bonus = CHF 5/hour for low supply + CHF 3/hour for a booking within 24 hours. Maximum CHF 8/hour. Only eligible, available cleaners can accept.")
            st.write(f"Bonus for this duration · **{money(bonus * hours)}**")
            if count == 0:
                st.warning("No cleaner can cover this slot. The incentive indicates a recruitment need, not a bookable service.")
            st.info("The platform funds the incentive. It is locked with the booking and reduces the platform contribution, potentially below zero during the pilot.")
    with pilot:
        completed = [order for order in state.lc_orders if order["status"] == "Completed"]
        minutes = sum(order.get("actual_minutes", 0) for order in completed)
        paid = sum(order.get("final_quote", {}).get("gross", 0) for order in completed)
        bonuses = sum(order.get("final_quote", {}).get("bonus", 0) for order in completed)
        a, b, c = st.columns(3)
        a.metric("Sample profiles", len(CLEANERS))
        b.metric("Recorded completed hours", f"{minutes / 60:.1f}")
        c.metric("Cleaner gross + incentives", money(paid + bonuses))
        st.caption("These figures describe this session only.")
        st.write("Pilot measurement plan: repeat bookings, cleaner retention, declared hours, customer satisfaction, travel distance and training participation.")
        st.write("Workshop focus: resource and network analysis, sharing model, sustainability, reflection and market fit.")


def terms():
    hero("Terms & Privacy", "Pilot operating proposal for the Luzern Clean presentation.")
    st.caption(TERMS_VERSION + " · Draft for team discussion and launch review.")
    booking_tab, cleaner_tab, privacy_tab = st.tabs(["Household bookings", "Cleaner participation", "Privacy & support"])
    with booking_tab:
        st.markdown("""
**Service and employment concept**

The household is the proposed employer. Luzern Clean coordinates matching and intends
to support administration, payroll and provider relationships. Live contracts, payroll,
statutory deductions, employer costs and insurance arrangements require confirmation
before the service can launch. This prototype records requests and calculates estimates.

**Pricing**

Cleaner gross pay is CHF 35 per hour. The sample customer labour rate is CHF 42.68 per
hour, including CHF 7.68 for platform administration. Extras are separately itemised.
Employer contributions are not yet included in this pilot estimate. A time-slot
discount applies only to the administration component. Platform-funded cleaner
incentives are shown separately and are fixed when the booking is requested.

**Time and scope**

The booking shows estimated hours. Agreed billable minutes determine the final demo
calculation. Additional time requires household approval. Add-on tasks must fit within
the agreed duration. High-level exterior work, hazardous materials and specialist
cleaning are outside this prototype's scope.

**Cancellation proposal**

More than 48 hours before the visit: no charge.
From 24 through 48 hours before the visit: 50% of estimated cleaner gross pay.
Less than 24 hours before the visit: 100% of estimated cleaner gross pay.
Compensation is allocated fully to the cleaner. Extras and platform fees are excluded.
This prototype calculates a compensation record and does not process a payment.

**Problems or replacement requests**

Report access issues, unsafe conditions or service concerns through the support form.
A replacement must be agreed with the household. A complaint is recorded for review.
No automatic insurance or service guarantee is created by this prototype.
""")
    with cleaner_tab:
        st.markdown("""
**Joining the network**

Apply, submit the sample document checklist, attend an interview and complete the
proposed assessment. Upload receipt means pending review. A human decision is required
before platform approval. Uploaded records do not establish official certification.

**Fair pay and choice**

CHF 35/hour is the fixed gross hourly pay assumption. It is not a net-pay estimate.
Eligible low-supply and short-notice bonuses are funded by the platform and added to
gross pay. Cleaners can accept or decline offered bookings.

**Documents**

The proposed review covers identity, work eligibility, criminal record and debt
collection extracts, plus experience and references. The need, proportionality,
review criteria and retention of each record must be confirmed before live onboarding.

**Community**

Learning, product trials and partnership activities are optional. Partner listings are
opportunities for collaboration, and do not indicate signed agreements.
""")
    with privacy_tab:
        st.markdown("""
**Prototype data handling**

Sample personal details, bookings, inquiries and document metadata stay in the current
Streamlit session. They can disappear when the session ends. Files selected in the
uploader travel to the application server and are checked in memory. The application
does not write document bytes to disk, publish them, or send them to a partner.
After successful submission the uploader is reset, and only document type and size
are retained. Use blank/sample documents without personal information.

**Service integrations**

Google Maps buttons open the selected town or route on Google's service. The built-in
map uses town-level coordinates. Card choices are demonstration labels.
No payment, payroll, notification or external document verification is executed.

**Your controls**

Remove saved addresses or payment labels from Account. Household onboarding records
can be deleted on the onboarding page. Use the button below to clear your session.
A production service needs authenticated accounts, access-controlled storage, an
identified data controller, a retention schedule and suitable provider agreements.
""")
        if st.button("Clear all application session data"):
            for key in list(state):
                if key.startswith("lc_"):
                    del state[key]
            st.rerun()
        st.subheader("Report a problem")
        with st.form("support"):
            category = st.selectbox("Topic", ["Booking", "Cleaner application", "Safety", "Privacy", "Other"])
            reference = st.text_input("Reference, if any", max_chars=50)
            message = st.text_area("Message · sample details only", max_chars=1000)
            if st.form_submit_button("Save support request"):
                if not message.strip():
                    st.error("Please enter a message.")
                else:
                    ticket = "SUP-" + uuid4().hex[:6].upper()
                    state.lc_tickets.append({"reference": ticket, "booking": reference,
                        "category": category, "message": message.strip()})
                    st.success(f"Sample support request saved · {ticket}. No message has been sent.")



EXPLORE_PAGE = st.Page(explore, title="Explore", icon=":material/explore:", default=True)
MAP_PAGE = st.Page(service_map, title="Service Map", icon=":material/map:", url_path="service-map")
BOOKINGS_PAGE = st.Page(bookings, title="Bookings", icon=":material/calendar_month:", url_path="bookings")
ACCOUNT_PAGE = st.Page(account, title="Account", icon=":material/person:", url_path="account")
ABOUT_PAGE = st.Page(about, title="About Us", icon=":material/business:", url_path="about")
JOIN_PAGE = st.Page(become_cleaner, title="Become a Cleaner", icon=":material/person_add:", url_path="become-a-cleaner")
PROFILE_PAGE = st.Page(profile, title="Cleaner profile", url_path="cleaner")
CHECKOUT_PAGE = st.Page(checkout, title="Review visit", url_path="review")
DETAIL_PAGE = st.Page(booking_detail, title="Booking details", url_path="booking")
PERSONAL_PAGE = st.Page(personal, title="Personal info", url_path="personal-info")
ADDRESSES_PAGE = st.Page(addresses, title="Saved addresses", url_path="addresses")
PAYMENTS_PAGE = st.Page(payments, title="Payment methods", url_path="payments")
SETTINGS_PAGE = st.Page(settings, title="Account settings", url_path="settings")

PARTNER_PAGE = st.Page(partnerships, title="Business & Partners", icon=":material/handshake:", url_path="partners")
COMMUNITY_PAGE = st.Page(community, title="Cleaner Community", icon=":material/groups:", url_path="community")
TERMS_PAGE = st.Page(terms, title="Terms & Privacy", icon=":material/policy:", url_path="terms")
VERIFICATION_PAGE = st.Page(household_verification, title="Household onboarding", url_path="household-onboarding")
MAIN_PAGES = [EXPLORE_PAGE, MAP_PAGE, BOOKINGS_PAGE, ACCOUNT_PAGE, ABOUT_PAGE, JOIN_PAGE,
              PARTNER_PAGE, COMMUNITY_PAGE, TERMS_PAGE]
page = st.navigation(
    [
        *MAIN_PAGES, PROFILE_PAGE, CHECKOUT_PAGE, DETAIL_PAGE,
        PERSONAL_PAGE, ADDRESSES_PAGE, PAYMENTS_PAGE, SETTINGS_PAGE, VERIFICATION_PAGE,
    ],
    position="hidden",
)

st.html(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Instrument+Serif&display=swap');

    :root { --lc-ink: #172e25; --lc-green: #1c6048; --lc-muted: #506c5e; }
    .stApp, [data-testid="stHeader"] { background: #f4f7f2; }
    [data-testid="stMainBlockContainer"] {
        max-width: 1200px;
        padding-top: 2.6rem;
        padding-bottom: 3rem;
        font-family: "DM Sans", sans-serif;
        color: var(--lc-ink);
    }
    [data-testid="stMainBlockContainer"] :is(h1,h2,h3,p,label) { color: var(--lc-ink); }
    [data-testid="stPageLink"] a { border-radius: 12px; }
    [data-testid="stPageLink"] a:hover { background: #e3efe6; }
    .lc-brand {
        display: inline-flex;
        align-items: center;
        gap: .65rem;
        color: var(--lc-ink);
        font-weight: 700;
        font-size: 1.3rem;
    }
    .lc-brand span, .lc-identity > span { display: grid; place-items: center; }
    .lc-brand span {
        width: 38px; height: 38px;
        background: var(--lc-green); color: white; border-radius: 12px;
        font-size: .92rem;
    }
    .lc-hero {
        padding: clamp(28px, 6vw, 66px);
        border-radius: 26px;
        background: radial-gradient(ellipse at 95% 0%, #4a8e6f, transparent 58%),
                    linear-gradient(125deg, #103126, #225840);
    }
    .lc-hero h1 {
        color: white !important;
        font: 400 clamp(2.8rem, 7vw, 5.3rem)/.98 "Instrument Serif", Georgia, serif;
        margin: 0;
        padding: 0;
    }
    .lc-hero p { margin: 14px 0 0; color: #e5f1e8 !important; max-width: 56ch; }
    .lc-identity { display: flex; align-items: center; gap: 12px; }
    .lc-identity > span {
        width: 48px; height: 48px;
        flex: 0 0 48px;
        background: #e0eee4; color: #185940; border-radius: 15px;
        font-weight: 700;
    }
    .lc-identity strong { display: block; font-size: 1.12rem; color: var(--lc-ink); }
    .lc-identity small { display: block; color: var(--lc-muted); }
    .lc-offer {
        display: inline-block;
        padding: 5px 10px;
        background: #e1f0e4;
        color: #154932;
        border-radius: 999px;
        font-size: .84rem;
        font-weight: 700;
    }
    [data-testid="stVerticalBlockBorderWrapper"] { background: #fff; border-radius: 17px; }
    button[kind="primary"] {
        background: var(--lc-green); color: #fff; border-color: var(--lc-green);
    }
    button[kind="primary"]:hover { background: #164a38; color: #fff; border-color: #164a38; }
    @media (max-width: 640px) {
        [data-testid="stMainBlockContainer"] { padding-top: 2rem; }
        .lc-hero { border-radius: 18px; }
    }
    </style>
    <div class="lc-brand"><span>LC</span>Luzern Clean</div>
    """
)

with st.sidebar:
    st.markdown("### Luzern Clean")
    for destination in MAIN_PAGES:
        st.page_link(destination)
for column, destination in zip(st.columns(4), [EXPLORE_PAGE, MAP_PAGE, BOOKINGS_PAGE, ACCOUNT_PAGE]):
    with column:
        st.page_link(destination, width="stretch")

st.divider()
page.run()
st.divider()
st.caption("Luzern Clean · Platform demo · Sample profiles and prices · Session-only data")
