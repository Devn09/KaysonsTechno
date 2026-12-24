"""Product structure and copy for the Kaysons site.

GROUPS are the five product groups. Each range belongs to one group and opens as a sheet
on the Products page. Optional keys on a range:
    "image":  path of the photograph, e.g. "assets/products/cable-glands.webp"
    "series": list of {"name": ..., "note": ..., "documents": [{"label": ..., "href": ...}]}
A group carries "lead" (one line for the Products page) and may carry "image" (upright, 4:5, for the
home page), "image_wide" (landscape, 16:10, subject right of centre, for the Products page) and "alt".
A range may carry "image" (landscape) and "alt" for its sheet.
"""

GROUPS = [
    {"id": "enclosures", "title": "Enclosures", "image_wide": "assets/products/group-enclosures.webp",
     "alt": "Kaysons flameproof enclosure with operators and lamps fitted in the cover",
     "lead": "Flameproof and increased-safety housings, from junction boxes to complete control stations."},
    {"id": "cable-glands-accessories", "title": "Cable glands and accessories", "image_wide": "assets/products/group-gland.webp",
     "alt": "Kaysons cable gland taken apart along its axis",
     "lead": "Everything that completes a cable entry: glands, adaptors, reducers, elbows and plugs."},
    {"id": "plugs-sockets", "title": "Plugs and sockets", "image_wide": "assets/products/group-plug.webp",
     "alt": "Plug withdrawn from its socket",
     "lead": "Power connections for portable and maintenance equipment in the hazardous area."},
    {"id": "cover-mounting-accessories", "title": "Cover mounting accessories", "image_wide": "assets/products/group-operators.webp",
     "alt": "Indicator lamp, a push button, a selector switch and an emergency stop on a cover",
     "lead": "The operators and lamps that turn an enclosure into a control station."},
    {"id": "sensor-heads", "title": "Sensor and connector heads", "image_wide": "assets/products/group-head.webp",
     "alt": "Kaysons sensor head with its screw cover and seal ring lifted off the body, showing the twin cable entries",
     "lead": "Termination heads for temperature sensors and heating elements."},
]

RANGES = [
    {
        "id": "ex-d-enclosures", "group": "enclosures", "title": "Flameproof enclosures Ex d",
        "image": "assets/products/sheet-enclosure.webp", "alt": "Kaysons flameproof enclosure, cover bolted to the body",
        "lead": "Cast and fabricated enclosures for junction boxes, control stations, motor starters and instrument housings.",
        "text": "Body and cover are machined to form the flameproof joint, and cable entries are threaded directly into the enclosure wall.",
        "features": ["Aluminium alloy or stainless steel", "Viewing windows and hinged covers", "Push buttons, switches and lamps fitted in the cover"],
    },
    {
        "id": "ex-e-enclosures", "group": "enclosures", "title": "Increased-safety enclosures Ex e",
        "lead": "Terminal and junction enclosures, supplied empty or fitted with terminals.",
        "text": "For circuits that do not arc or spark in normal service. The cover seals to the body with a gasket.",
        "features": ["Empty enclosures and terminal boxes", "Terminal quantity and size set by the application"],
    },
    {
        "id": "cable-glands", "image": "assets/products/sheet-gland.webp", "alt": "Kaysons cable gland taken apart along its axis", "group": "cable-glands-accessories", "title": "Cable glands",
        "lead": "Glands for armoured and unarmoured cables.",
        "text": "A gland retains the cable, seals on its sheath and carries the type of protection of the enclosure through the entry.",
        "features": ["Double compression: sealed on the inner and the outer sheath", "Selected by cable diameter"],
    },
    {
        "id": "nipples-couplings", "group": "cable-glands-accessories", "title": "Nipples and couplings",
        "lead": "Threaded connectors that join two entries or two enclosures.",
        "text": "A nipple carries a male thread at each end; a coupling carries female threads.",
        "features": ["Male and female combinations", "Equal and unequal sizes"],
    },
    {
        "id": "reducers-sockets", "group": "cable-glands-accessories", "title": "Reducers and sockets",
        "lead": "Adaptors between thread sizes and thread forms.",
        "text": "They match a gland or conduit to an entry of a different size, or convert one thread form to another.",
        "features": ["Reducing and enlarging", "Conversion between metric and NPT"],
    },
    {
        "id": "y-t-adaptors", "group": "cable-glands-accessories", "title": "Y and T adaptors",
        "lead": "Branch adaptors that bring two cables into one entry.",
        "text": "Used where a device has a single entry, or an enclosure has fewer entries than the installation needs.",
        "features": ["Right-angle T form", "Acute-angle Y form for easier cable routing"],
    },
    {
        "id": "elbows", "group": "cable-glands-accessories", "title": "Elbows",
        "lead": "Right-angle fittings for cable entries and conduit.",
        "text": "Fitted where a straight gland would foul adjacent equipment, or where the cable runs parallel to the enclosure wall.",
        "features": ["90° change of direction", "Male-to-female and female-to-female forms"],
    },
    {
        "id": "blanking-plugs", "group": "cable-glands-accessories", "title": "Blanking plugs",
        "lead": "Plugs that close the unused entries of an enclosure.",
        "text": "An unused entry is closed with a plug that maintains the type of protection of the enclosure.",
        "features": ["Fitted and removed only with a tool"],
    },
    {
        "id": "breather-plugs", "group": "cable-glands-accessories", "title": "Breather plugs",
        "lead": "Breather and drain plugs that relieve condensation.",
        "text": "Changes of temperature draw moist air into an enclosure. The plug equalises the pressure and, at the lowest point, drains the water.",
        "features": ["Breathing and draining in one device"],
    },
    {
        "id": "plugs-and-sockets", "image": "assets/products/sheet-plug.webp", "alt": "Plug withdrawn from its socket", "group": "plugs-sockets", "title": "Plugs and sockets",
        "lead": "Plug, socket and switch-socket assemblies for portable and maintenance equipment.",
        "text": "Switch-socket arrangements isolate the contacts before the plug is inserted or withdrawn.",
        "features": ["Wall-mounted sockets with matching plugs", "Current rating and number of poles to requirement"],
    },
    {
        "id": "cover-mounted-devices", "image": "assets/products/sheet-operators.webp", "alt": "Operators and lamps on a cover", "group": "cover-mounting-accessories", "title": "Cover mounting accessories",
        "lead": "Push buttons, selector switches and indicating lamps fitted through an enclosure cover.",
        "text": "Each device passes through the cover on a joint that maintains the type of protection, and acts on a contact block or lamp unit inside.",
        "features": ["Push buttons and selector switches", "Indicating lamps"],
    },
    {
        "id": "connection-heads", "image": "assets/products/sheet-head.webp", "alt": "Kaysons sensor head with its screw cover and seal ring lifted off the body, showing the twin cable entries", "group": "sensor-heads", "title": "Sensor and connector heads",
        "lead": "Connection heads for resistance thermometers, thermocouples and heaters.",
        "text": "The head houses the terminal block at the end of a sensor or heating element and provides the cable entry.",
        "features": ["RTD, thermocouple and heater terminations", "Multipurpose heads for general terminations"],
    },
]


# What each range sheet shows, in the manner of a data sheet: highlights first, then the description, then technical data.
# Only facts that hold for the whole range belong here; anything model-specific is supplied with the offer.
HIGHLIGHTS = {
    "ex-d-enclosures": ["Aluminium alloy or stainless steel", "Bolted cover, hinged on request, with or without viewing window", "Push buttons, switches and lamps fitted in the cover", "Cable entries threaded into the wall, metric or NPT"],
    "ex-e-enclosures": ["Empty enclosure or complete terminal box", "Terminal quantity and size set by the application", "Cover sealed to the body with a gasket"],
    "cable-glands": ["For armoured and unarmoured cables", "Double compression: sealed on the inner and the outer sheath", "Selected by cable diameter", "Metric and NPT entry threads"],
    "nipples-couplings": ["Male and female combinations", "Equal and unequal sizes", "Metric and NPT threads"],
    "reducers-sockets": ["Reducing and enlarging", "Conversion between metric and NPT"],
    "y-t-adaptors": ["Right-angle T form", "Acute-angle Y form for easier cable routing", "Two cables into one entry"],
    "elbows": ["90° change of direction", "Male-to-female and female-to-female forms"],
    "blanking-plugs": ["Closes an unused entry", "Maintains the type of protection of the enclosure", "Fitted and removed only with a tool"],
    "breather-plugs": ["Breathing and draining in one device", "Equalises pressure inside the enclosure", "Fitted at the lowest point to drain condensate"],
    "plugs-and-sockets": ["Wall-mounted sockets with matching plugs", "Switch-socket versions isolate the contacts first", "Current rating and number of poles to requirement"],
    "cover-mounted-devices": ["Push buttons and selector switches", "Indicating lamps", "Fitted through the cover on a joint that maintains the type of protection"],
    "connection-heads": ["RTD, thermocouple and heater terminations", "Screw cover with seal ring", "Two side cable entries and a bottom entry for the sensor", "Multipurpose heads for general terminations"],
}
DATA = {
    "ex-d-enclosures": [("Type of protection", "Flameproof enclosure, Ex d"), ("Equipment groups", "I, IIA, IIB, IIC"), ("Hazardous areas", "Zones 1 and 2"), ("Construction", "Cast or fabricated"),
                        ("Material", "Aluminium alloy or stainless steel"), ("Cable entries", "Metric or NPT, threaded into the enclosure wall"), ("Finish", "Powder coated or painted, colour to requirement"), ("Certificate", "Supplied with the offer for the selected model")],
    "ex-e-enclosures": [("Type of protection", "Increased safety, Ex e"), ("Hazardous areas", "Zones 1 and 2"), ("Versions", "Empty enclosure, terminal box"), ("Cover seal", "Gasket"),
                        ("Terminals", "Quantity and size to the application"), ("Certificate", "Supplied with the offer for the selected model")],
    "cable-glands": [("Cable types", "Armoured and unarmoured"), ("Sealing", "Double compression, inner and outer sheath"), ("Entry threads", "Metric and NPT"), ("Selection", "By cable diameter")],
    "nipples-couplings": [("Function", "Joins two entries or two enclosures"), ("Forms", "Nipple (male to male), coupling (female to female)"), ("Sizes", "Equal and unequal"), ("Threads", "Metric and NPT")],
    "reducers-sockets": [("Function", "Adapts thread size or thread form"), ("Forms", "Reducer, enlarger, socket"), ("Threads", "Metric and NPT, and between the two")],
    "y-t-adaptors": [("Function", "Brings two cables into one entry"), ("Forms", "T (right angle), Y (acute angle)"), ("Threads", "Metric and NPT")],
    "elbows": [("Function", "Turns a cable entry or conduit through 90°"), ("Forms", "Male to female, female to female"), ("Threads", "Metric and NPT")],
    "blanking-plugs": [("Function", "Closes an unused entry"), ("Removal", "With a tool only"), ("Threads", "Metric and NPT")],
    "breather-plugs": [("Function", "Breathing and draining"), ("Position", "Lowest point of the enclosure for draining"), ("Threads", "Metric and NPT")],
    "plugs-and-sockets": [("Versions", "Plug and socket, switch-socket"), ("Mounting", "Wall-mounted socket"), ("Rating", "Current and number of poles to requirement"), ("Certificate", "Supplied with the offer for the selected model")],
    "cover-mounted-devices": [("Devices", "Push button, selector switch, indicating lamp"), ("Mounting", "Through the enclosure cover"), ("Inside the enclosure", "Contact block or lamp unit"), ("Certificate", "Supplied with the offer for the selected model")],
    "connection-heads": [("Terminations", "RTD, thermocouple, heater, general"), ("Cover", "Screw cover with seal ring"), ("Entries", "Two side cable entries, one bottom entry for the sensor"), ("Entry threads", "Metric and NPT"), ("Certificate", "Supplied with the offer for the selected model")],
}
for _r in RANGES:
    _r["features"] = HIGHLIGHTS.get(_r["id"], _r["features"])
    _r["data"] = DATA.get(_r["id"], [])
