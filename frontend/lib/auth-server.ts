// frontend/lib/auth-server.ts
// Better Auth server configuration for Next.js API routes

import { betterAuth } from "better-auth";

export const auth = betterAuth({
  // Use the secret for JWT signing (shared with backend)
  secret: process.env.BETTER_AUTH_SECRET,

  // Base URL for auth endpoints
  baseURL: process.env.NEXT_PUBLIC_APP_URL || "http://localhost:3000",

  // Email and password authentication
  emailAndPassword: {
    enabled: true,
    // For hackathon simplicity, auto-confirm emails
    requireEmailVerification: false,
  },

  // Session configuration - JWT mode for stateless auth
  session: {
    // Use JWT for session tokens (required for FastAPI backend verification)
    expiresIn: 60 * 60 * 24 * 7, // 7 days
    updateAge: 60 * 60 * 24, // 1 day
  },

  // Database adapter - using in-memory for hackathon simplicity
  // For production, configure a proper database adapter
  database: {
    type: "memory",
  },
});
