from db.database import db
from models import User, Trek, Booking, ActivityLog

def seed_data():
    if User.query.filter_by(role="admin").first():
        return  # already seeded

    admin = User(name="Admin", email="admin@trek.com", role="admin", status="active")
    admin.set_password("admin123")
    db.session.add(admin)

    staff1 = User(name="Rajan Sherpa", email="rajan@trek.com",
                  role="staff", status="active", phone="9800000001")
    staff1.set_password("staff123")
    staff2 = User(name="Priya Rana", email="priya@trek.com",
                  role="staff", status="active", phone="9800000002")
    staff2.set_password("staff123")
    db.session.add_all([staff1, staff2])
    db.session.flush()

    treks = [
        Trek(name="Annapurna Base Camp", location="Annapurna, Nepal",
             difficulty="Moderate", duration_days=10, total_slots=20,
             available_slots=18, assigned_staff_id=staff1.id,
             status="Open", start_date="2026-08-01", end_date="2026-08-10",
             description="A classic trek through rhododendron forests to the spectacular Annapurna Sanctuary.",
             price=599.0),
        Trek(name="Everest Base Camp Trek", location="Khumbu, Nepal",
             difficulty="Hard", duration_days=14, total_slots=15,
             available_slots=15, assigned_staff_id=staff1.id,
             status="Open", start_date="2026-09-15", end_date="2026-09-28",
             description="The world-famous trek to the base of the highest mountain on Earth.",
             price=899.0),
        Trek(name="Valley of Flowers", location="Uttarakhand, India",
             difficulty="Easy", duration_days=5, total_slots=30,
             available_slots=30, assigned_staff_id=staff2.id,
             status="Open", start_date="2026-07-20", end_date="2026-07-24",
             description="A gentle trek through a UNESCO World Heritage site blooming with wildflowers.",
             price=249.0),
        Trek(name="Roopkund Trek", location="Chamoli, India",
             difficulty="Hard", duration_days=8, total_slots=20,
             available_slots=20, assigned_staff_id=staff2.id,
             status="Approved", start_date="2026-10-05", end_date="2026-10-12",
             description="Trek to the mysterious glacial lake with ancient skeletal remains.",
             price=449.0),
        Trek(name="Triund Hill Trek", location="Dharamshala, India",
             difficulty="Easy", duration_days=2, total_slots=50,
             available_slots=50, status="Open",
             start_date="2026-07-01", end_date="2026-07-02",
             description="A short, scenic overnight trek with panoramic Dhauladhar views.",
             price=99.0),
    ]
    db.session.add_all(treks)

    trekker = User(name="Alex Trekker", email="alex@trek.com",
                   role="trekker", status="active", phone="9811111111")
    trekker.set_password("trek123")
    db.session.add(trekker)
    db.session.flush()

    booking = Booking(user_id=trekker.id, trek_id=treks[0].id)
    treks[0].available_slots -= 1
    db.session.add(booking)

    log = ActivityLog(type="registration",
                      message="System initialized with admin and sample data")
    db.session.add(log)
    db.session.commit()