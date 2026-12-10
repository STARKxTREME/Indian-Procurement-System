# IPS Backend

Express + MongoDB backend for the Indian Procurement System (IPS) project.

## Setup

```bash
npm install
cp .env.example .env   # then edit MONGO_URI, JWT_SECRET etc.
npm run dev
```

Requires a running MongoDB instance (local or Atlas) at the URI set in `.env`.

## Structure

```
src/
├── config/db.js                    MongoDB connection
├── models/                         Mongoose schemas
│   ├── User.js
│   ├── Conversation.js             messages[] holds the whole chat
│   └── Standard.js                 reference data for IS standards
├── routes/
│   ├── auth.routes.js              /api/auth/*
│   └── conversation.routes.js      /api/conversations/*
├── controllers/                    route handlers
├── services/modelClient.js         <-- MOCK recommendation logic, swap when model is ready
├── middleware/auth.middleware.js   JWT verification
└── app.js
server.js                           entry point
```

## API

| Method | Endpoint                         | Auth | Description                          |
|--------|-----------------------------------|------|---------------------------------------|
| POST   | /api/auth/signup                  | no   | create account                        |
| POST   | /api/auth/login                   | no   | login, returns JWT                    |
| GET    | /api/auth/me                      | yes  | current user                          |
| GET    | /api/conversations                | yes  | list user's conversations             |
| GET    | /api/conversations/:id            | yes  | one conversation with full messages   |
| POST   | /api/conversations                | yes  | start new conversation `{ text }`     |
| POST   | /api/conversations/:id/messages   | yes  | follow-up message `{ text }`          |

All authenticated requests need header: `Authorization: Bearer <token>`

## Connecting the real model

Everything currently returns mock standards from `src/services/modelClient.js`.
Once the teammate's transformer model is deployed as a service (e.g. FastAPI on
`MODEL_SERVICE_URL`), open that file and swap the body of `getRecommendation()`
for the commented-out real implementation — no other file needs to change.
