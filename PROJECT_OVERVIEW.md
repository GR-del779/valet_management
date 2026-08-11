# Valet Parking Management System (`valet_management`)

A comprehensive, multi-tenant, WhatsApp-integrated Valet Parking Management application built on top of the **Frappe Framework**.

---

## 🚀 Key Features & Architecture

### 1. Multi-Tenant Organization Support
- **`Organization` DocType**: Manages active client organizations (`organization_name`, `is_active`).
- **`Key Tag` DocType**: Physical key tag management.
  - Linked to a specific **Organization** via `organization` link field.
  - `organization_key_tag`: Per-organization descriptive tag label (e.g. `101`, `A-1`). Uniqueness on `(organization + organization_key_tag)` is enforced via custom hooks.
  - Global stable naming series: `KT-.####` (e.g. `KT-0001`, `KT-0002`).

### 2. QR Code & Deeplink Generation
- Automatic QR Code PNG generation on `Key Tag` creation using Frappe File attachments.
- Encodes WhatsApp deeplinks formatted as:
  `https://wa.me/<whatsapp_number>?text=PARK%20<tag_number>`

### 3. Ticket Lifecycle Management (`Parking Ticket`)
- **Statuses**:
  1. `Awaiting Parking`
  2. `Parked`
  3. `Retrieval Requested`
  4. `On The Way`
  5. `Vehicle Ready`
  6. `Delivered`
- Automatic timestamping for each stage (`parked_time`, `retrieval_requested_time`, `on_the_way_time`, `vehicle_ready_time`, `delivered_time`).
- 4-digit retrieval PIN security check for vehicle handover.
- Ticket repark functionality.
- Real-time event publishing (`valet_ticket_update`) via Frappe Socket.IO.

### 4. WhatsApp & CRM Integration
- Required apps: `frappe_whatsapp` and `frappe_whatsapp_chatbot`.
- Outbound automated WhatsApp notification triggers for ticket status changes (`On The Way`, `Vehicle Ready`, `Delivered`).
- CRM Lead synchronization on ticket creation and updates.

### 5. Progressive Web App (PWA) / Attendant Frontend
- Modern Vue.js + Vite frontend (`/valet/`) for parking attendants.
- Real-time ticket queue dashboard and status transitions.

---

## 🛠️ Stack & Dependencies

- **Backend Framework**: Frappe Framework (Python / MariaDB)
- **Frontend**: Vue.js, Vite, Vanilla CSS, Socket.IO Client
- **Messaging**: `frappe_whatsapp`, `frappe_whatsapp_chatbot`
- **Python Libraries**: `qrcode`, `pillow`, `base64`, `requests`

---

## 📋 Data Model Overview

```mermaid
erDiagram
    ORGANIZATION ||--o{ KEY_TAG : "owns"
    ORGANIZATION {
        string organization_name PK
        boolean is_active
    }
    KEY_TAG ||--o| PARKING_TICKET : "currently using"
    KEY_TAG {
        string name PK "KT-XXXX"
        string organization FK
        string organization_key_tag
        string tag_number
        string status "Available / In Use"
        string qr_deeplink
        string qr_image
    }
    PARKING_TICKET {
        string name PK
        string key_tag FK
        string token_number
        string status
        string vehicle_number
        string customer_phone
        string retrieval_pin
        datetime drop_off_time
        datetime parked_time
    }
```

---

## 🔧 Database Migration & Patches

- `valet_management.patches.backfill_organization_and_key_tag`: Backfills pre-existing Key Tags with `"Default Organization"` and sets `organization_key_tag`.
- `valet_management.patches.revert_key_tag_naming`: Restores stable `KT-XXX` primary keys using `frappe.rename_doc()` while logging updates to console.

---

## ⚡ Quick Bench Commands

```bash
# Run migrations on local site
bench --site park.local migrate

# Clear site cache & restart bench
bench --site park.local clear-cache
bench restart
```
