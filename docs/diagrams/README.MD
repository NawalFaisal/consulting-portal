## CLASS DIAGRAM
```mermaid
classDiagram
    class Service {
        +int id
        +str name
        +str description
        +str price
    }

    class Inquiry {
        +int id
        +str company_name
        +str contact_name
        +str email
        +str message
        +str status
        +datetime created_at
    }

    class TimeSlot {
        +int id
        +datetime start_time
        +datetime end_time
        +bool is_booked
    }

    class Booking {
        +int id
        +int slot_id
        +str client_name
        +str company_name
        +str email
        +datetime created_at
    }

    class Admin {
        +int id
        +str username
        +str password_hash
    }

    class BookingRules {
        <<utility>>
        +ensure_bookable(start_time, is_booked, now) void
    }

    class InquiryRules {
        <<utility>>
        +validate_status(status) str
    }

    Booking "0..1" --> "1" TimeSlot : claims
```

## SEQUENCE DIAGRAM
```mermaid
sequenceDiagram
    actor Client
    participant JS as booking.js
    participant API as bookings router
    participant Rules as booking_rules
    participant DB as SQLite

    Client->>JS: submit booking form
    JS->>API: POST /bookings
    API->>DB: db.get(TimeSlot, slot_id)
    DB-->>API: slot

    alt slot not found
        API-->>JS: 404 Time slot not found
    else slot found
        API->>Rules: ensure_bookable(start_time, is_booked, now)

        alt slot already booked
            Rules-->>API: SlotConflictError
            API-->>JS: 409 This time slot is already booked
            JS->>API: GET /slots
            API-->>JS: refreshed list
            JS-->>Client: conflict shown, slot gone from list
        else slot in the past
            Rules-->>API: PastSlotError
            API-->>JS: 400 Cannot book a time slot in the past
        else slot bookable
            Rules-->>API: returns
            API->>DB: insert Booking, set is_booked = true
            DB-->>API: committed
            API-->>JS: 201 BookingOut
            JS-->>Client: Consultation booked
        end
    end
```

## ARCHITECTURE DIAGRAM
```mermaid
flowchart TD
    subgraph browser["Browser"]
        pages["index · inquiry · booking · admin"]
        apijs["api.js — fetch wrapper"]
        pages --- apijs
    end

    subgraph routes["Route layer — app/routers/"]
        r["services · inquiries · bookings · auth"]
    end

    subgraph logicl["Logic layer — app/logic/"]
        l["booking_rules · inquiry_rules<br/>no FastAPI imports"]
    end

    subgraph datal["Data layer"]
        m["models.py — SQLAlchemy ORM"]
        db[("consulting.db<br/>SQLite")]
        m --- db
    end

    apijs -->|HTTP / JSON| r
    r --> l
    r --> m

    apitests["tests/api/<br/>via TestClient"] -.->|HTTP| r
    unittests["tests/unit/<br/>direct function calls"] -.-> l
```