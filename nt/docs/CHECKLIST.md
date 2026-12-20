# NT Development Checklist

## Phase 1 — Foundation
- [x] Expo monorepo mobile app
- [x] Central brand and theme configuration
- [x] Expo Router shell and five-tab navigation
- [x] Light/dark token foundation
- [x] English/Tamil/Hindi i18next resources
- [x] Shared screen, card and button components

## Phase 2 — Auth and dashboard
- [x] Splash, welcome, login, OTP, recovery, registration and setup
- [x] Demo authentication credentials and OTP
- [x] Owner dashboard, header, KPIs and quick actions
- [ ] SecureStore-backed production session restoration

## Phase 3 — Customers
- [x] Customer list, search and detail routes
- [x] Add/edit/document/risk/credit screens
- [x] Unreachable customer review
- [ ] Full PATCH CRUD and contact attempt API

## Phase 4 — Loans
- [x] Loan list, create draft, detail, schedule and closure routes
- [ ] Loan approval/disbursement API workflows

## Phase 5 — Collections
- [x] Collection dashboard, upcoming, overdue, record, review, receipt and history
- [x] Payment API with idempotency and no overpayment
- [ ] Full reversal and immutable receipt workflow

## Phase 6 — Risk/reminders
- [x] Reminder, history and settings screens
- [x] WhatsApp restriction status
- [ ] Automatic suppression worker

## Phase 7 — Management
- [x] Income/expenses, reports, employees, roles, settings and language

## Phase 8 — Integration/hardening
- [x] Seeded JSON APIs and Swagger
- [x] Basic API tests
- [ ] Full emulator E2E and PostgreSQL migration
- [x] Three role entry flows: Super Admin, Admin and Travel Agent
- [x] Tenant-scoped customer duplicate and update APIs
- [x] Travel Agent assignment and daily report APIs
- [ ] Native contact/camera/offline synchronization
