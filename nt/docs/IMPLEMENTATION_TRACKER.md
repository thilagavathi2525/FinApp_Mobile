# NT Implementation Tracker

## Completed
- Expo app foundation, branded navigation and shared components
- Role-aware demo authentication for Super Admin, Business Admin and Travel Agent
- Tenant-scoped customer CRUD APIs and duplicate mobile-number checks
- Customer assignment API with assignment history
- Role and tenant guards on dashboard, loans and repayments
- Cash/UPI collection status handling and idempotent repayment replay
- Instalment and loan balance updates for confirmed cash collections
- Daily report submission with server-calculated cash variance
- Support ticket creation and role-scoped ticket listing
- Super Admin and Travel Agent role entry screens
- Docker Compose with PostgreSQL and Redis services
- Seed reset and role/tenant fixture support
- Backend API tests and Android export validation

## Remaining before production
- Replace JSON demo persistence with PostgreSQL migrations and SQLAlchemy repositories
- Complete native contact picker, camera/gallery and secure document storage
- Complete full loan approval/disbursement/reversal workflows
- Complete PDF generation, push/SMS/WhatsApp adapters and notification outbox
- Complete offline encrypted drafts and synchronization conflict handling
- Complete support ticket conversations and feature flag management
- Add complete E2E role and tenant isolation test automation

## Known limitations
- JSON storage is development-only and has no PostgreSQL RLS yet
- External SMS, WhatsApp, push, CIBIL, S3 and app-store integrations use demo/gated states
- Native contact permissions require a development build and platform configuration
- PDF and Excel exports remain to be completed with production templates
- Reports and reconciliation APIs are initial server implementations, not audit-certified accounting
