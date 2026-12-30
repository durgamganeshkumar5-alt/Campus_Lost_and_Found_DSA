"""
Synthetic seed dataset for CampusFind (60 records + sample claims).
Includes:
- Duplicate item names (e.g., Black Water Bottle, Student ID Card, Casio Calculator)
- Clear lost/found potential match pairs
- Unmatched lost items (no-match test cases)
- Recovered items
- Multiple fictional claims (no real personal data)
"""

SEED_ITEMS = [
    # --- Match Pair 1: Black Water Bottle ---
    {"id": "CF1001", "name": "Black Water Bottle", "category": "Bottle", "description": "Matte black Milton steel bottle with blue cap", "location": "Central Library", "date": "2026-12-01", "report_type": "lost", "status": "active"},
    {"id": "CF1002", "name": "Black Water Bottle", "category": "Bottle", "description": "Steel black water bottle found near reading table 4", "location": "Central Library", "date": "2026-12-02", "report_type": "found", "status": "active"},

    # --- Duplicate Name: Black Water Bottle (different location/date) ---
    {"id": "CF1003", "name": "Black Water Bottle", "category": "Bottle", "description": "Black thermos bottle with small dent", "location": "Sports Complex", "date": "2026-12-05", "report_type": "lost", "status": "active"},
    {"id": "CF1004", "name": "Black Water Bottle", "category": "Bottle", "description": "Black bottle left on badminton bench", "location": "Sports Complex", "date": "2026-12-06", "report_type": "found", "status": "active"},

    # --- Match Pair 2: Student ID Card ---
    {"id": "CF1005", "name": "Student ID Card", "category": "ID Card", "description": "B.Tech V Sem ID card with purple lanyard (placeholder)", "location": "Main Canteen", "date": "2026-12-03", "report_type": "lost", "status": "active"},
    {"id": "CF1006", "name": "Student ID Card", "category": "ID Card", "description": "College ID card in purple strap handed to desk", "location": "Main Canteen", "date": "2026-12-03", "report_type": "found", "status": "active"},
    {"id": "CF1007", "name": "Student ID Card", "category": "ID Card", "description": "Sample ID card without holder", "location": "Academic Block A", "date": "2026-12-10", "report_type": "found", "status": "active"},

    # --- Match Pair 3: Casio Calculator ---
    {"id": "CF1008", "name": "Casio Calculator", "category": "Electronics", "description": "Casio fx-991EX scientific calculator", "location": "Academic Block B", "date": "2026-12-04", "report_type": "lost", "status": "active"},
    {"id": "CF1009", "name": "Casio Calculator", "category": "Electronics", "description": "Black Casio fx-991EX found under bench in room 204", "location": "Academic Block B", "date": "2026-12-05", "report_type": "found", "status": "active"},
    {"id": "CF1010", "name": "Casio Calculator", "category": "Electronics", "description": "Silver scientific calculator with cover", "location": "Seminar Hall", "date": "2026-12-08", "report_type": "lost", "status": "active"},

    # --- Match Pair 4: Blue Umbrella ---
    {"id": "CF1011", "name": "Blue Umbrella", "category": "Accessories", "description": "Foldable navy blue umbrella with curved handle", "location": "Academic Block A", "date": "2026-12-07", "report_type": "lost", "status": "active"},
    {"id": "CF1012", "name": "Blue Umbrella", "category": "Accessories", "description": "Dark blue folding umbrella near main corridor", "location": "Academic Block A", "date": "2026-12-08", "report_type": "found", "status": "active"},

    # --- Match Pair 5: USB Flash Drive ---
    {"id": "CF1013", "name": "USB Flash Drive", "category": "Electronics", "description": "SanDisk 32GB red and black pendrive", "location": "Computer Lab 2", "date": "2026-12-09", "report_type": "lost", "status": "active"},
    {"id": "CF1014", "name": "USB Flash Drive", "category": "Electronics", "description": "32GB SanDisk USB drive left plugged into PC-18", "location": "Computer Lab 2", "date": "2026-12-09", "report_type": "found", "status": "active"},
    {"id": "CF1015", "name": "USB Flash Drive", "category": "Electronics", "description": "Silver 64GB metal flash drive", "location": "Computer Lab 1", "date": "2026-12-12", "report_type": "found", "status": "active"},

    # --- Match Pair 6: Wireless Earbuds ---
    {"id": "CF1016", "name": "Wireless Earbuds", "category": "Electronics", "description": "White earbuds charging case with scratch on lid", "location": "Auditorium", "date": "2026-12-11", "report_type": "lost", "status": "active"},
    {"id": "CF1017", "name": "Wireless Earbuds Case", "category": "Electronics", "description": "White TWS earbuds case found in row G", "location": "Auditorium", "date": "2026-12-12", "report_type": "found", "status": "active"},

    # --- Match Pair 7: Hostel Keys ---
    {"id": "CF1018", "name": "Hostel Room Key", "category": "Keys", "description": "Brass room key with wooden oval keychain", "location": "Main Canteen", "date": "2026-12-13", "report_type": "lost", "status": "active"},
    {"id": "CF1019", "name": "Room Key with Keychain", "category": "Keys", "description": "Single brass key on wooden tag", "location": "Main Canteen", "date": "2026-12-14", "report_type": "found", "status": "active"},

    # --- Match Pair 8: DSA Textbook ---
    {"id": "CF1020", "name": "Data Structures Textbook", "category": "Books", "description": "Blue hardcover DSA book with sticky notes", "location": "Central Library", "date": "2026-12-14", "report_type": "lost", "status": "active"},
    {"id": "CF1021", "name": "Data Structures Textbook", "category": "Books", "description": "Blue DSA textbook left on 2nd floor shelf", "location": "Central Library", "date": "2026-12-15", "report_type": "found", "status": "active"},

    # --- Recovered Items (demonstrate completed recovery) ---
    {"id": "CF1022", "name": "Black Leather Wallet", "category": "Accessories", "description": "Bi-fold wallet with campus bus pass (demo)", "location": "Parking Lot", "date": "2026-11-20", "report_type": "lost", "status": "recovered"},
    {"id": "CF1023", "name": "Black Leather Wallet", "category": "Accessories", "description": "Wallet returned to owner after claim verification", "location": "Parking Lot", "date": "2026-11-21", "report_type": "found", "status": "recovered"},
    {"id": "CF1024", "name": "Laptop Charger", "category": "Electronics", "description": "65W Type-C Dell charger", "location": "Computer Lab 1", "date": "2026-11-25", "report_type": "found", "status": "recovered"},
    {"id": "CF1025", "name": "Spectacles Case", "category": "Accessories", "description": "Grey hard case with reading glasses", "location": "Seminar Hall", "date": "2026-11-27", "report_type": "found", "status": "recovered"},
    {"id": "CF1026", "name": "Steel Lunch Box", "category": "Other", "description": "Two-tier round tiffin box in blue bag", "location": "Main Canteen", "date": "2026-11-28", "report_type": "found", "status": "recovered"},

    # --- Additional Lost Items (mix of matches & no-match cases) ---
    {"id": "CF1027", "name": "Red Violin Bow", "category": "Other", "description": "Uncommon music item - no-match test case", "location": "Auditorium", "date": "2026-12-15", "report_type": "lost", "status": "active"},
    {"id": "CF1028", "name": "Green Lab Manual", "category": "Books", "description": "Operating Systems lab observation book", "location": "Computer Lab 2", "date": "2026-12-16", "report_type": "lost", "status": "active"},
    {"id": "CF1029", "name": "Silver Wrist Watch", "category": "Accessories", "description": "Analog metal strap watch", "location": "Sports Complex", "date": "2026-12-16", "report_type": "lost", "status": "active"},
    {"id": "CF1030", "name": "Bike Key Set", "category": "Keys", "description": "Two keys with black rubber Honda tag", "location": "Parking Lot", "date": "2026-12-17", "report_type": "lost", "status": "active"},
    {"id": "CF1031", "name": "Canvas Backpack", "category": "Bags", "description": "Dark grey backpack with front zip pocket", "location": "Academic Block B", "date": "2026-12-17", "report_type": "lost", "status": "active"},
    {"id": "CF1032", "name": "Power Bank 10000mAh", "category": "Electronics", "description": "Black slim power bank with short cable", "location": "Central Library", "date": "2026-12-18", "report_type": "lost", "status": "active"},
    {"id": "CF1033", "name": "Spiral Notebook", "category": "Books", "description": "Computer Networks notes with yellow cover", "location": "Academic Block A", "date": "2026-12-18", "report_type": "lost", "status": "active"},
    {"id": "CF1034", "name": "Library Borrower Card", "category": "ID Card", "description": "Placeholder library card number LIB-045", "location": "Central Library", "date": "2026-12-19", "report_type": "lost", "status": "active"},
    {"id": "CF1035", "name": "Transparent Water Bottle", "category": "Bottle", "description": "1L plastic sipper bottle with measurement lines", "location": "Sports Complex", "date": "2026-12-19", "report_type": "lost", "status": "active"},
    {"id": "CF1036", "name": "Denim Jacket", "category": "Accessories", "description": "Light blue medium denim jacket", "location": "Auditorium", "date": "2026-12-20", "report_type": "lost", "status": "active"},
    {"id": "CF1037", "name": "Orange Pencil Pouch", "category": "Bags", "description": "Zippered pouch containing pens and compass", "location": "Academic Block B", "date": "2026-12-20", "report_type": "lost", "status": "active"},
    {"id": "CF1038", "name": "HDMI Adapter", "category": "Electronics", "description": "Type-C to HDMI white converter dongle", "location": "Seminar Hall", "date": "2026-12-21", "report_type": "lost", "status": "active"},
    {"id": "CF1039", "name": "Cycle Lock Key", "category": "Keys", "description": "Small silver cylindrical key", "location": "Parking Lot", "date": "2026-12-21", "report_type": "lost", "status": "active"},
    {"id": "CF1040", "name": "Engineering Graphics Kit", "category": "Other", "description": "Drafter and set squares in black roll", "location": "Academic Block A", "date": "2026-12-22", "report_type": "lost", "status": "active"},
    {"id": "CF1041", "name": "Blue Ballpoint Pen Set", "category": "Other", "description": "Box of 5 blue gel pens", "location": "Main Canteen", "date": "2026-12-22", "report_type": "lost", "status": "active"},
    {"id": "CF1042", "name": "Hostel ID Pass", "category": "ID Card", "description": "White hostel entry card (demo data)", "location": "Hostel Block B", "date": "2026-12-23", "report_type": "lost", "status": "active"},
    {"id": "CF1043", "name": "Purple Cap", "category": "Accessories", "description": "Cotton baseball cap with white stitch", "location": "Sports Complex", "date": "2026-12-23", "report_type": "lost", "status": "active"},
    {"id": "CF1044", "name": "Algorithm Design Book", "category": "Books", "description": "Paperback reference book with folded corner", "location": "Central Library", "date": "2026-12-24", "report_type": "lost", "status": "active"},
    {"id": "CF1045", "name": "Pink Flask Bottle", "category": "Bottle", "description": "500ml insulated flask bottle", "location": "Academic Block B", "date": "2026-12-24", "report_type": "lost", "status": "active"},

    # --- Additional Found Items ---
    {"id": "CF1046", "name": "Silver Wrist Watch", "category": "Accessories", "description": "Found near football ground bleachers", "location": "Sports Complex", "date": "2026-12-17", "report_type": "found", "status": "active"},
    {"id": "CF1047", "name": "Power Bank", "category": "Electronics", "description": "Black rectangular 10000mAh power bank", "location": "Central Library", "date": "2026-12-19", "report_type": "found", "status": "active"},
    {"id": "CF1048", "name": "Spiral Notebook", "category": "Books", "description": "Yellow cover notebook with network diagrams", "location": "Academic Block A", "date": "2026-12-19", "report_type": "found", "status": "active"},
    {"id": "CF1049", "name": "Grey Backpack", "category": "Bags", "description": "Canvas bag found in room 302 after class", "location": "Academic Block B", "date": "2026-12-18", "report_type": "found", "status": "active"},
    {"id": "CF1050", "name": "Black Sunglasses", "category": "Accessories", "description": "Wayfarer style sunglasses on canteen chair", "location": "Main Canteen", "date": "2026-12-19", "report_type": "found", "status": "active"},
    {"id": "CF1051", "name": "Bike Key", "category": "Keys", "description": "Two keys with black rubber tag found near gate 2", "location": "Parking Lot", "date": "2026-12-18", "report_type": "found", "status": "active"},
    {"id": "CF1052", "name": "Type-C HDMI Adapter", "category": "Electronics", "description": "White display adapter left on podium", "location": "Seminar Hall", "date": "2026-12-22", "report_type": "found", "status": "active"},
    {"id": "CF1053", "name": "Green Lab Manual", "category": "Books", "description": "Green practical manual found beside printer", "location": "Computer Lab 2", "date": "2026-12-17", "report_type": "found", "status": "active"},
    {"id": "CF1054", "name": "Steel Water Bottle", "category": "Bottle", "description": "Silver plain steel bottle 750ml", "location": "Seminar Hall", "date": "2026-12-20", "report_type": "found", "status": "active"},
    {"id": "CF1055", "name": "Yellow Raincoat Pouch", "category": "Bags", "description": "Small yellow waterproof pouch", "location": "Parking Lot", "date": "2026-12-21", "report_type": "found", "status": "active"},
    {"id": "CF1056", "name": "Lab Coat White", "category": "Other", "description": "Cotton chemistry lab coat size L", "location": "Academic Block A", "date": "2026-12-22", "report_type": "found", "status": "active"},
    {"id": "CF1057", "name": "Wired Headphones", "category": "Electronics", "description": "Black over-ear headphones in cloth bag", "location": "Central Library", "date": "2026-12-23", "report_type": "found", "status": "active"},
    {"id": "CF1058", "name": "Blue Pencil Pouch", "category": "Bags", "description": "Pouch with ruler and two pencils", "location": "Academic Block B", "date": "2026-12-23", "report_type": "found", "status": "active"},
    {"id": "CF1059", "name": "Metal Locker Key", "category": "Keys", "description": "Small numbered locker key #14", "location": "Sports Complex", "date": "2026-12-24", "report_type": "found", "status": "active"},
    {"id": "CF1060", "name": "Brown Diary", "category": "Books", "description": "Small pocket diary with elastic band", "location": "Hostel Block B", "date": "2026-12-24", "report_type": "found", "status": "active"},
]

SEED_CLAIMS = [
    {
        "item_id": "CF1023",
        "item_name": "Black Leather Wallet",
        "claimant_name": "Demo Student A",
        "contact_info": "student.a@example.edu",
        "proof_description": "Wallet has campus bus pass sticker inside the left flap.",
        "status": "approved",
        "reviewer_note": "Verified details with campus security desk.",
    },
    {
        "item_id": "CF1002",
        "item_name": "Black Water Bottle",
        "claimant_name": "Demo Student B",
        "contact_info": "student.b@example.edu",
        "proof_description": "Matte black Milton bottle with blue cap left at reading table 4.",
        "status": "pending",
        "reviewer_note": "",
    },
    {
        "item_id": "CF1009",
        "item_name": "Casio Calculator",
        "claimant_name": "Demo Student C",
        "contact_info": "student.c@example.edu",
        "proof_description": "fx-991EX model with small sticker on the back cover.",
        "status": "pending",
        "reviewer_note": "",
    },
    {
        "item_id": "CF1014",
        "item_name": "USB Flash Drive",
        "claimant_name": "Demo Student D",
        "contact_info": "student.d@example.edu",
        "proof_description": "Contains folder named Sem5_DSA_Notes on 32GB SanDisk drive.",
        "status": "pending",
        "reviewer_note": "",
    },
]
