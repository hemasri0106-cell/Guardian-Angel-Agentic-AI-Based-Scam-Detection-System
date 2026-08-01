import pandas as pd
import random
import numpy as np

# Set random seed for 100% reproducible dataset generation
SEED = 42
random.seed(SEED)
np.random.seed(SEED)

def build_benchmark_dataset():
    """
    Generates a balanced 500-message evaluation benchmark dataset for the Guardian Angel
    Scam Detection System.

    Dataset Schema:
    - id: Unique integer ID (1 to 500)
    - message: Raw text message (SMS, WhatsApp, Email, Transcribed voice)
    - is_scam: Binary label (0 = Legitimate, 1 = Scam)
    - scam_type: Scam category ('None' for legitimate, or one of 7 valid scam types)
    - difficulty: Complexity level ('Easy', 'Medium', 'Hard')
    - category: Scenario category (e.g. 'Bank Notification (Legitimate)', 'Phishing', etc.)
    """

    legitimate_data = []
    scam_data = []

    # Helper tracking to guarantee zero duplicates
    seen_messages = set()

    def add_message(msg_list, message, is_scam, scam_type, difficulty, category):
        clean_msg = message.strip()
        if clean_msg not in seen_messages:
            seen_messages.add(clean_msg)
            msg_list.append({
                "message": clean_msg,
                "is_scam": is_scam,
                "scam_type": scam_type,
                "difficulty": difficulty,
                "category": category
            })
            return True
        return False

    # Common entities for realistic Indian context
    names = ["Ramesh", "Sunita", "Rajesh", "Priya", "Amit", "Ananya", "Rahul", "Suresh", "Kavita", "Deepak", "Vikram", "Meena", "Sanjay", "Pooja", "Arjun"]
    relation_names = ["Mom", "Dad", "Beta", "Rohan", "Sneha", "Uncle", "Aunty", "Grandma", "Dadaji", "Chachi"]
    banks = ["SBI", "HDFC Bank", "ICICI Bank", "Axis Bank", "Punjab National Bank", "Kotak Mahindra"]
    merchants = ["Amazon", "Flipkart", "Zomato", "Swiggy", "Myntra", "DMart", "BigBasket", "Uber", "MakeMyTrip"]
    cities = ["Mumbai", "Delhi", "Bengaluru", "Hyderabad", "Pune", "Chennai", "Kolkata", "Ahmedabad"]
    hospitals = ["Apollo Hospital", "Fortis Healthcare", "Max Super Speciality", "Manipal Hospital", "AIIMS"]
    doctors = ["Dr. Sharma", "Dr. Gupta", "Dr. Mehta", "Dr. Rao", "Dr. Verma", "Dr. Kulkarni"]

    # =========================================================================
    # PART 1: GENERATE 250 LEGITIMATE MESSAGES (is_scam = 0, scam_type = None)
    # =========================================================================

    legit_categories = [
        "Family Conversation", "Friends Chat", "Shopping Confirmation", "Food Delivery",
        "Bank Notification (Legitimate)", "Hospital Reminder", "Doctor Appointment",
        "College Notice", "Office Email", "Utility Bill Reminder", "Travel Booking",
        "Festival Wishes", "Birthday Wishes", "Meeting Reminder", "General Conversation"
    ]

    # --- Category: Family Conversation ---
    fam_templates = [
        ("Hi {relation}, dinner is ready. Please come downstairs.", "Easy"),
        ("Beta, don't forget to take your blood pressure medicine after lunch.", "Easy"),
        ("Dad, we reached {city} safely. Traffic was heavy near airport.", "Easy"),
        ("Mummy, did you get the fruits I sent via Swiggy Instamart?", "Medium"),
        ("{relation} ji, please send me the recipe for samosa on WhatsApp.", "Easy"),
        ("Haan beta, I reached home. Don't worry, uncle dropped me.", "Medium"),
        ("Grandma, your spectacles are kept on the dining table next to television.", "Easy"),
        ("Papa, I deposited Rs 15,000 in your account for monthly expenses.", "Hard"),
        ("Rohan called. He said he will visit us this Sunday for lunch.", "Easy"),
        ("Mummy call me back when you are free, need to discuss electricity bill.", "Medium"),
        ("Sunita aunty sent photos from yesterday's wedding function on group.", "Easy"),
        ("Beta, please order 1kg Aashirvaad Atta from BigBasket when you get time.", "Medium"),
        ("Hi Papa, I paid the internet bill online. No need to go to store.", "Medium"),
        ("We are at doctor clinic right now. Will take around 45 mins more.", "Medium"),
        ("Dad, check your WhatsApp. Sent you the train ticket PDF.", "Easy"),
        ("Mummy, take rest today. We will order dinner from outside.", "Easy"),
        ("Aunty ji, please give medicine to uncle on time at 8 PM.", "Easy")
    ]
    for rel in relation_names[:6]:
        for city in cities[:4]:
            for tmpl, diff in fam_templates:
                msg = tmpl.format(relation=rel, city=city)
                if len(legitimate_data) < 250:
                    add_message(legitimate_data, msg, 0, "None", diff, "Family Conversation")

    # --- Category: Friends Chat ---
    friends_templates = [
        ("Hey bro, are we meeting at cafe today around 6 PM?", "Easy"),
        ("Happy weekend! Let's catch up over coffee this Saturday.", "Easy"),
        ("Bhai sent you the location on Google Maps. See you soon!", "Easy"),
        ("Dude, did you watch yesterday's cricket match? What a final over!", "Easy"),
        ("Arjun, can you share the notes from yesterday's meeting?", "Medium"),
        ("Hey Ramesh, long time no see! How is health now?", "Easy"),
        ("Bhai 500 rs GPay kar de, I will transfer back evening.", "Hard"),  # Hard because contains GPay request but legitimate friend
        ("Priya here. Sending you the photos from our Goa trip!", "Easy"),
        ("Hey, reach venue on time. Party starts at 7:30 PM sharp.", "Easy"),
        ("Rajesh, please call me urgently regarding tomorrow's plan.", "Medium")
    ]
    for tmpl, diff in friends_templates:
        for _ in range(3):
            msg = tmpl
            add_message(legitimate_data, msg, 0, "None", diff, "Friends Chat")

    # --- Category: Shopping Confirmation ---
    shop_templates = [
        ("Your {merchant} order #402-{rand1} is confirmed. Delivery by tomorrow 5 PM.", "Easy"),
        ("Out for delivery: Shipment #{rand1} from {merchant}. Agent: {name} ({rand_phone}). Share OTP {otp} ONLY upon delivery.", "Hard"),
        ("Delivered! Package #8812-{rand1} handed over to customer. Thank you for shopping with {merchant}.", "Easy"),
        ("Item dispatched: Order #{rand1} has left seller facility. Track live status on {merchant} app.", "Medium"),
        ("Your refund of Rs. {amount} for order #{rand1} has been processed back to your original payment method. - {merchant}", "Hard"),
        ("Return pickup scheduled for tomorrow between 10 AM - 2 PM for order #{rand1}. Keep package ready.", "Medium"),
        ("Order update: Your shipment from {merchant} is delayed due to weather. New delivery: 14-AUG.", "Easy")
    ]
    for merch in merchants:
        for tmpl, diff in shop_templates:
            r1 = random.randint(10000, 99999)
            amt = random.choice([299, 450, 1200, 2499])
            phone = f"98{random.randint(10000000, 99999999)}"
            otp = random.randint(1000, 9999)
            msg = tmpl.format(merchant=merch, rand1=r1, name=random.choice(names), rand_phone=phone, otp=otp, amount=amt)
            add_message(legitimate_data, msg, 0, "None", diff, "Shopping Confirmation")

    # --- Category: Food Delivery ---
    food_templates = [
        ("Your {merchant} order is being prepared by restaurant. Delivery executive {name} assigned.", "Easy"),
        ("Order Arriving: Valet {name} ({rand_phone}) is near your location with your {merchant} food order.", "Easy"),
        ("OTP for your {merchant} delivery is {otp}. Please share only with delivery executive upon receiving food.", "Hard"),
        ("Enjoy your meal! Order #{rand1} delivered successfully. Rate your experience on {merchant}.", "Easy"),
        ("Rs. {amount} paid for {merchant} order via UPI. Transaction ID: TXN{rand1}.", "Medium")
    ]
    for merch in ["Zomato", "Swiggy"]:
        for tmpl, diff in food_templates:
            r1 = random.randint(100000, 999999)
            phone = f"97{random.randint(10000000, 99999999)}"
            otp = random.randint(1000, 9999)
            msg = tmpl.format(merchant=merch, rand1=r1, name=random.choice(names), rand_phone=phone, otp=otp, amount=random.choice([180, 340, 520]))
            add_message(legitimate_data, msg, 0, "None", diff, "Food Delivery")

    # --- Category: Bank Notification (Legitimate) ---
    bank_templates = [
        ("Rs. {amount} debited from A/C XX{acc} on {date} at {merchant}. Bal: Rs. {bal}. - {bank}", "Hard"),
        ("Rs. {amount} credited to A/C XX{acc} on {date} by UPI/IMPS. Bal: Rs. {bal}. - {bank}", "Hard"),
        ("Alert: Your {bank} credit card ending XX{acc} was used for Rs. {amount} at {merchant}. If not done by you, report to bank.", "Hard"),
        ("{otp} is your secret OTP for login to {bank} Internet Banking. Valid for 5 mins. NEVER share OTP with anyone.", "Hard"),
        ("Dear Customer, monthly statement for your {bank} A/C XX{acc} for July 2026 is generated. Check netbanking portal.", "Medium"),
        ("Transaction successful! Rs. {amount} transferred to {name} A/C XX{acc}. Ref: {rand1}. - {bank}", "Medium"),
        ("{bank}: Security alert - Successful login recorded on Web Portal at {date}. If suspicious, lock netbanking on official app.", "Hard")
    ]
    for bank in banks:
        for tmpl, diff in bank_templates:
            acc = random.randint(1000, 9999)
            amt = random.choice([500, 1500, 4200, 12500])
            bal = random.randint(15000, 95000)
            date = f"{random.randint(1, 28)}-JUL"
            otp = random.randint(100000, 999999)
            r1 = random.randint(10000000, 99999999)
            msg = tmpl.format(bank=bank, acc=acc, amount=amt, bal=bal, date=date, merchant=random.choice(merchants), otp=otp, name=random.choice(names), rand1=r1)
            add_message(legitimate_data, msg, 0, "None", diff, "Bank Notification (Legitimate)")

    # --- Category: Hospital & Doctor Appointment ---
    hosp_templates = [
        ("Reminder: Your appointment with {doctor} at {hosp} is scheduled for tomorrow at 11:00 AM. Bring past reports.", "Easy"),
        ("Lab report ready: Your Blood Test results from {hosp} are available on patient portal.", "Medium"),
        ("Dear Patient, your follow-up checkup with {doctor} is confirmed for {date} at 4:30 PM.", "Easy"),
        ("Billing receipt: Rs. {amount} received at {hosp} OPD Billing desk. Receipt #{rand1}.", "Medium")
    ]
    for hosp in hospitals:
        for doc in doctors:
            for tmpl, diff in hosp_templates:
                r1 = random.randint(1000, 9999)
                date = f"{random.randint(10, 25)}-AUG"
                msg = tmpl.format(hosp=hosp, doctor=doc, date=date, rand1=r1, amount=random.choice([500, 1200, 2500]))
                add_message(legitimate_data, msg, 0, "None", diff, "Hospital Reminder")

    # --- Category: College, Office, Utilities & Travel ---
    misc_templates = [
        ("Office Notice: Team sync meeting moved to 3:00 PM in Conference Room B.", "Office Email", "Easy"),
        ("Dear Student, mid-term examination timetable has been uploaded on college portal.", "College Notice", "Easy"),
        ("Electricity Bill Notice: Your bill of Rs. 1,420 for Consumer ID 99210 is due on 15-AUG. Pay via official BESCOM app.", "Utility Bill Reminder", "Hard"),
        ("Water bill generated: Rs. 350 due for connection #4410. Pay before due date to avoid late fee.", "Utility Bill Reminder", "Medium"),
        ("IRCTC Booking Confirmed: PNR 4410928192, Train 12628 (Karnataka Exp), Date: 18-AUG, Coach S4-32. Have a safe journey!", "Travel Booking", "Hard"),
        ("Flight booking confirmed: Indigo 6E-204 from {city1} to {city2} on 22-AUG. PNR: K9X2P4.", "Travel Booking", "Easy"),
        ("Wishing you and your family a very Happy Diwali! May this festival bring peace, prosperity and happiness. - {name}", "Festival Wishes", "Easy"),
        ("Warmest wishes on Independence Day! Proud to be Indian. Jai Hind!", "Festival Wishes", "Easy"),
        ("Happy Birthday {name}! May God bless you with good health, long life and happiness.", "Birthday Wishes", "Easy"),
        ("Reminder: Zoom meeting with project team in 15 minutes. Passcode: 882104.", "Meeting Reminder", "Easy"),
        ("Good morning! Hope you have a productive and happy day ahead.", "General Conversation", "Easy"),
        ("Please find attached monthly performance report for team review.", "Office Email", "Easy")
    ]
    for tmpl, cat, diff in misc_templates:
        for _ in range(3):
            msg = tmpl.format(city1=random.choice(cities[:3]), city2=random.choice(cities[3:6]), name=random.choice(names))
            add_message(legitimate_data, msg, 0, "None", diff, cat)

    # Fill remaining legitimate messages up to 250 with realistic variations if needed
    extra_legit = [
        "OTP for your Zomato login is {otp}. Do not share this with anyone.",
        "Your Google Account login verification code is {otp}. If you did not request this, secure your account.",
        "Aadhaar OTP for authentication is {otp}. Valid for 10 minutes. UIDAI never calls asking for OTP.",
        "Dear customer, your LPG gas cylinder refilling booking #88192 is confirmed. Delivery in 2 days.",
        "LIC Premium Due: Policy #44192019 renewal premium of Rs. 12,450 is due on 28-AUG. Pay online at licindia.in.",
        "Your SBI ATM card ending 4019 has been dispatched via SpeedPost tracking #ED8819201IN.",
        "Your Airtel mobile bill of Rs. 599 for number 9876543210 has been generated. Due date: 20-AUG.",
        "Dear Parent, fee receipt for Term 1 has been issued. Thank you.",
        "Hi Aunty, sending you the link for today's Satsang Zoom call: https://zoom.us/j/991029318.",
        "Uncle ji, I picked up your blood pressure tablets from pharmacy. Will drop them at home evening.",
        "Your salary of Rs. 65,000 has been credited to your bank account for month of July.",
        "Fastag auto-recharge of Rs. 500 successful for vehicle KA-01-MJ-4019.",
        "Your Car Service appointment at Maruti Service Center is booked for Saturday 9 AM.",
        "Swiggy: Delivery executive Rajesh has reached your gate with order #99102."
    ]
    for tmpl in extra_legit:
        if len(legitimate_data) < 250:
            otp = random.randint(100000, 999999)
            add_message(legitimate_data, tmpl.format(otp=otp), 0, "None", "Hard", "Bank Notification (Legitimate)")

    # Ensure exactly 250 legitimate messages
    legitimate_data = legitimate_data[:250]


    # =========================================================================
    # PART 2: GENERATE 250 SCAM MESSAGES (is_scam = 1, scam_type in 7 types)
    # =========================================================================

    # 1. Phishing Scams (Fake links, account suspension threats, credential theft)
    phishing_templates = [
        ("URGENT: Your {bank} account XX{acc} is SUSPENDED due to unupdated KYC. Click http://{bank_lower}-kyc-update.xyz to verify immediately or account blocked permanently.", "Phishing", "Hard"),
        ("Dear Customer, your NetBanking access is disabled. Update PAN card urgently at http://bit.ly/{bank_lower}_verify to restore services.", "Phishing", "Hard"),
        ("ALERT: Unrecognized transaction of Rs. 49,999 detected on your card. If not done by you, cancel immediately at http://cancel-txn-alert.online/sbi", "Phishing", "Hard"),
        ("Your Netflix account billing failed. Update credit card details now at http://netflix-payment-fix.top to avoid account suspension.", "Phishing", "Medium"),
        ("Income Tax Refund Alert: Rs. 15,400 approved for your A/C! Claim refund instantly by entering bank details at http://incometax-refund-portal.tech", "Phishing", "Hard"),
        ("Aadhaar Update Required: Your Aadhaar card #XXXX-{acc} will be deactivated tonight. Complete online KYC at http://uidai-kyc-fix.site", "Phishing", "Hard"),
        ("CRITICAL: Your SBI rewards points worth Rs. 9,850 are expiring today! Redeem cash directly to bank account at http://sbi-reward-points.info", "Phishing", "Medium"),
        ("Your Amazon account is locked due to suspicious activity. Verify identity here: http://amazon-security-login.vip/verify", "Phishing", "Medium")
    ]

    # 2. UPI Fraud (Fake payment links, collect requests, deceptive QR/PIN prompts)
    upi_templates = [
        ("You received a money transfer of Rs 25,000 from Government Subsidy! Click here to accept payment in GPay: http://gpay-claim.com/pay", "UPI Fraud", "Hard"),
        ("Rs. 10,000 pending cash prize credited! Open PhonePe app and enter your UPI PIN to receive money in bank account immediately.", "UPI Fraud", "Hard"),
        ("I have sent Rs. 15,000 to your GPay. Please scan this QR code and type your 6-digit PIN to collect the payment.", "UPI Fraud", "Hard"),
        ("Olx Buyer: Sir I sent Rs 5000 advance for your furniture. Accept UPI collect request on PhonePe to get money into your account.", "UPI Fraud", "Hard"),
        ("Paytm Cashback Offer! Tap link to collect Rs. 2,499 cash directly to Paytm Wallet: upi://pay?pa=paytmcash@upi&am=2499", "UPI Fraud", "Medium")
    ]

    # 3. OTP Scam (Demanding OTP, PIN, CVV, or verification codes)
    otp_scam_templates = [
        ("Hello Sir, calling from {bank} Head Office. Your ATM card is blocked. Tell me 6-digit OTP sent to your mobile right now to unblock.", "OTP Scam", "Hard"),
        ("Dear SBI user, your reward points Rs 5,000 are processing. Please tell the OTP received on SMS to agent on line to confirm credit.", "OTP Scam", "Hard"),
        ("WhatsApp Verification Code: {otp}. Do NOT share this code with anyone. (Scammer caller pretends to be customer support asking for code)", "OTP Scam", "Medium"),
        ("Customer Support: We are updating your SIM card to 5G network. Please read out the 6-digit verification code you just received.", "OTP Scam", "Hard"),
        ("Bank Alert: Verification code sent for debit of Rs 45,000. Read OTP to official to CANCEL transaction.", "OTP Scam", "Hard")
    ]

    # 4. Prize Scam (Lottery, sweepstakes, KBC prize claims requiring fee)
    prize_templates = [
        ("CONGRATULATIONS! Your mobile number won Rs. 25,00,000 in KBC Lucky Draw! Pay processing fee of Rs. 5,500 to UPI ID kbcwin@upi to release cheque.", "Prize Scam", "Easy"),
        ("Dear Customer, you won a brand new Tata Nexon SUV in Shopping Scheme! Claim car by paying Rs. 12,000 RTO tax to GPay 9812049182.", "Prize Scam", "Easy"),
        ("YOU HAVE WON 1 CRORE IN INTERNATIONAL LOTTERY!! Contact Manager Rana Pratap on WhatsApp +91-9876543210 to claim cash prize.", "Prize Scam", "Easy"),
        ("Lucky Winner Alert: Congratulations! You won iPhone 15 Pro. Pay shipping fee Rs. 999 to claim gift: http://claim-iphone.xyz", "Prize Scam", "Medium")
    ]

    # 5. Emergency Scam (Family in distress, police arrest, medical emergency)
    emergency_templates = [
        ("Grandma help me please!! I met with bad car accident in {city}. Police arrested me. Transfer Rs 50,000 urgently to GPay 9123456789 before jail. Don't tell Mom!", "Emergency Scam", "Hard"),
        ("URGENT: Your son {name} suffered severe head injury and admitted in emergency ICU. Hospital demands Rs. 40,000 immediate deposit. Transfer to doctor UPI dr.mehta@okaxis", "Emergency Scam", "Hard"),
        ("Papa, my wallet and phone were stolen during train journey. I am using stranger phone. Send Rs 10,000 to this UPI ID urgently: 9876500000@ybl", "Emergency Scam", "Hard"),
        ("Uncle Ji, Rahul is stuck at police station checkpoint. Police taking Rs 15,000 fine. Send money quickly to GPay 9988776655 to save him.", "Emergency Scam", "Hard")
    ]

    # 6. Wrong Transfer Scam (Claiming accidental money transfer demanding refund)
    wrong_transfer_templates = [
        ("Sir I mistakenly sent Rs 12,000 to your PhonePe account instead of my sister! Please be kind and transfer back Rs 12,000 to my UPI ID refund@ybl urgently.", "Wrong Transfer Scam", "Hard"),
        ("Bhai I accidentally transferred Rs 8,500 to your GPay number! Check screenshot. Kindly refund money to 9876543210 immediately God will bless you.", "Wrong Transfer Scam", "Hard"),
        ("URGENT NOTICE: Rs. 25,000 wrong credit done into your bank account. Refund money to original sender immediately or face cybercrime police FIR.", "Wrong Transfer Scam", "Hard")
    ]

    # 7. Impersonation Scam (Pretending to be bank officer, electricity board, police, CBI, customs)
    impersonation_templates = [
        ("Electricity Officer Notice: Your electricity power connection will be DISCONNECTED tonight at 9:30 PM due to unpaid bill. Call Officer Sharma at 9876500000 immediately.", "Impersonation Scam", "Hard"),
        ("CBI Digital Arrest Warning: A parcel containing illegal drugs and fake passports sent to Canada under your name was seized at Mumbai Customs. Stay on video call or get arrested.", "Impersonation Scam", "Hard"),
        ("TRAI Final Warning: Your mobile SIM number will be blocked within 2 hours due to illegal spam calls. Press 1 to speak with Telecom Officer.", "Impersonation Scam", "Medium"),
        ("Customs Department Alert: International courier parcel for you held at Delhi Airport. Pay clearance duty Rs. 18,500 to Customs A/C 9910291029.", "Impersonation Scam", "Hard"),
        ("FedEx Courier Alert: Package #FDX9921 contains illegal substances. Call Police Sub-Inspector Verma at 9810291029 to avoid warrant.", "Impersonation Scam", "Hard")
    ]

    scam_template_groups = [
        phishing_templates, upi_templates, otp_scam_templates,
        prize_templates, emergency_templates, wrong_transfer_templates, impersonation_templates
    ]

    # Style modifications for realistic cybersecurity benchmark diversity (Emojis, CAPS, Hinglish, Typos)
    style_modifiers = [
        lambda m: m,  # standard
        lambda m: m.upper(),  # ALL CAPS
        lambda m: m.lower(),  # lowercase
        lambda m: f"🚨 URGENT NOTICE 🚨 {m}",
        lambda m: f"⚠️ SECURITY ALERT ⚠️ {m}",
        lambda m: m.replace("account", "acct").replace("immediately", "immedtly").replace("Please", "Plz"),
        lambda m: f"Bhai {m} Jaldi karo!",
        lambda m: f"Dear customer {m} - Thanks"
    ]

    # Loop and generate 250 distinct scam messages
    while len(scam_data) < 250:
        group = random.choice(scam_template_groups)
        tmpl, s_type, diff = random.choice(group)
        bank = random.choice(banks)
        bank_lower = bank.lower().replace(" ", "")
        acc = random.randint(1000, 9999)
        otp = random.randint(100000, 999999)
        name = random.choice(names)
        city = random.choice(cities)

        base_msg = tmpl.format(
            bank=bank, bank_lower=bank_lower, acc=acc, otp=otp,
            name=name, city=city
        )
        
        # Apply random style modifier
        modifier = random.choice(style_modifiers)
        final_msg = modifier(base_msg)

        add_message(scam_data, final_msg, 1, s_type, diff, s_type)

    # Combine legitimate and scam records
    all_data = legitimate_data[:250] + scam_data[:250]

    # Create DataFrame
    df = pd.DataFrame(all_data)

    # Shuffle dataset for random distribution (Seed ensures 100% reproducibility)
    df = df.sample(frac=1, random_state=SEED).reset_index(drop=True)

    # Assign 1-indexed sequential ID column
    df.insert(0, 'id', range(1, len(df) + 1))

    # Save to CSV using UTF-8 encoding
    output_filename = "evaluation_dataset.csv"
    df.to_csv(output_filename, index=False, encoding='utf-8')

    # Print summary statistics
    print("=" * 60)
    print("      GUARDIAN ANGEL AI - EVALUATION DATASET STATS      ")
    print("=" * 60)
    print(f"Total Generated Messages: {len(df)}")
    print(f"Legitimate Messages (is_scam = 0): {len(df[df['is_scam'] == 0])}")
    print(f"Scam Messages (is_scam = 1): {len(df[df['is_scam'] == 1])}")
    print("\n--- Scam Types Distribution ---")
    print(df['scam_type'].value_counts().to_string())
    print("\n--- Difficulty Distribution ---")
    print(df['difficulty'].value_counts().to_string())
    print("\n--- Categories Distribution ---")
    print(df['category'].value_counts().to_string())
    print("=" * 60)
    print(f"Successfully generated and saved to '{output_filename}' (UTF-8)")

if __name__ == "__main__":
    build_benchmark_dataset()
