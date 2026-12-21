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
     "alt": "Kaysons KJC flameproof enclosures in eight sizes, side by side", "credit": "KJC series, from Kaysons CAD", "style": "--fit:contain;--pos:60%",
     "lead": "Flameproof and increased-safety housings, from junction boxes to complete control stations."},
    {"id": "cable-glands-accessories", "title": "Cable glands and accessories", "image_wide": "assets/products/group-gland.webp",
     "alt": "Illustration of a cable gland taken apart along the cable", "credit": "Illustration",
     "lead": "Everything that completes a cable entry: glands, adaptors, reducers, elbows and plugs."},
    {"id": "plugs-sockets", "title": "Plugs and sockets", "image_wide": "assets/products/group-plug.webp",
     "alt": "Illustration of a plug withdrawn from its socket", "credit": "Illustration",
     "lead": "Power connections for portable and maintenance equipment in the hazardous area."},
    {"id": "cover-mounting-accessories", "title": "Cover mounting accessories", "image_wide": "assets/products/group-operators.webp",
     "alt": "Illustration of an indicator lamp, a push button, a selector switch and an emergency stop on a cover", "credit": "Illustration",
     "lead": "The operators and lamps that turn an enclosure into a control station."},
    {"id": "sensor-heads", "title": "Sensor and connector heads", "image_wide": "assets/products/group-head.webp",
     "alt": "Kaysons sensor head with its screw cover and seal ring lifted off the body, showing the twin cable entries", "credit": "Type B head, from Kaysons CAD",
     "lead": "Termination heads for temperature sensors and heating elements."},
]

RANGES = [
    {
        "id": "ex-d-enclosures", "group": "enclosures", "title": "Flameproof enclosures Ex d",
        "image": "assets/products/kjc-enclosure-wide.webp", "alt": "Kaysons KJC flameproof enclosure, cover bolted to the body",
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
        "id": "cable-glands", "image": "assets/products/group-gland.webp", "alt": "Illustration of a cable gland taken apart along the cable", "credit": "Illustration", "group": "cable-glands-accessories", "title": "Cable glands",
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
        "id": "plugs-and-sockets", "image": "assets/products/group-plug.webp", "alt": "Illustration of a plug withdrawn from its socket", "credit": "Illustration", "group": "plugs-sockets", "title": "Plugs and sockets",
        "lead": "Plug, socket and switch-socket assemblies for portable and maintenance equipment.",
        "text": "Switch-socket arrangements isolate the contacts before the plug is inserted or withdrawn.",
        "features": ["Wall-mounted sockets with matching plugs", "Current rating and number of poles to requirement"],
    },
    {
        "id": "cover-mounted-devices", "image": "assets/products/group-operators.webp", "alt": "Illustration of operators and lamps on a cover", "credit": "Illustration", "group": "cover-mounting-accessories", "title": "Cover mounting accessories",
        "lead": "Push buttons, selector switches and indicating lamps fitted through an enclosure cover.",
        "text": "Each device passes through the cover on a joint that maintains the type of protection, and acts on a contact block or lamp unit inside.",
        "features": ["Push buttons and selector switches", "Indicating lamps"],
    },
    {
        "id": "connection-heads", "image": "assets/products/group-head.webp", "alt": "Kaysons sensor head with its screw cover and seal ring lifted off the body, showing the twin cable entries", "credit": "Type B head, from Kaysons CAD", "group": "sensor-heads", "title": "Sensor and connector heads",
        "lead": "Connection heads for resistance thermometers, thermocouples and heaters.",
        "text": "The head houses the terminal block at the end of a sensor or heating element and provides the cable entry.",
        "features": ["RTD, thermocouple and heater terminations", "Multipurpose heads for general terminations"],
    },
]
