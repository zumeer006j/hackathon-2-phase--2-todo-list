// frontend/app/api/auth/[...all]/route.ts
// Better Auth catch-all API route handler

import { auth } from "@/lib/auth-server";
import { toNextJsHandler } from "better-auth/next-js";

export const { GET, POST } = toNextJsHandler(auth);
