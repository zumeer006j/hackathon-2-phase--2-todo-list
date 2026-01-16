// frontend/lib/auth.ts
// Better Auth client configuration for Phase II

import { createAuthClient } from "better-auth/react";

// Create the Better Auth client for frontend use
export const authClient = createAuthClient({
  // Base URL points to the Next.js API route handler for Better Auth
  baseURL: process.env.NEXT_PUBLIC_BETTER_AUTH_URL || "/api/auth",
});

// Export convenience methods for use in components
export const { signIn, signUp, signOut, useSession } = authClient;
