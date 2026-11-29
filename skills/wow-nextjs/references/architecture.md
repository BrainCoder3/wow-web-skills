# Architecture (App Router)

```
src/
  app/                          # routing only: thin pages composing features
    (marketing)/page.tsx        # route groups for layouts, not URLs
    (app)/dashboard/page.tsx
    api/webhooks/stripe/route.ts  # only real external HTTP needs
    layout.tsx  error.tsx  loading.tsx  not-found.tsx  global-error.tsx
    sitemap.ts  robots.ts  manifest.ts  opengraph-image.tsx
    globals.css                 # tokens + base (from wow-design)
  features/
    billing/
      components/               # UI of this feature (Server by default)
      server/                   # queries.ts (DAL calls), actions.ts ('use server', safeAction)
      schemas.ts                # zod: inputs + DTOs
      types.ts
      index.ts                  # public API: what other code may import
    auth/ ...
  components/ui/                # design-system primitives: Button, Input, Dialog, Toast, Skeleton
  components/layout/            # Header, Footer, Nav, Container
  lib/
    dal.ts  env.ts  safe-action.ts  rate-limit.ts  safe-redirect.ts  logger.ts  utils.ts
    db/ (client, schema, migrations)
  styles/ (tokens.css, motion.css)
  tests/ (unit, e2e, security)
public/ (real assets only)
```

## Boundaries
- `app/**` may import `features/*` (public API), `components/*`, `lib/*`. **Features never import from `app/`.** A feature imports another feature only via its `index.ts`.
- `lib/db` is used only by `features/*/server` and `lib/dal`.
- Client Components receive **props that are DTOs**, never ORM rows.
- Enforce with ESLint `no-restricted-imports` / `eslint-plugin-boundaries` (`assets/eslint.config.mjs`).

## Naming and size
Folders kebab-case; components PascalCase; one component per file (small helpers may colocate); hooks `useX`; actions verbs (`createProject`); schema names `ProjectInput`/`ProjectDTO`. Files < 300 lines, functions < 50, nesting <= 3; extract when a second use appears, not before.

## Example feature (projects)
```ts
// features/projects/schemas.ts
export const ProjectInput = z.strictObject({ name: z.string().trim().min(1).max(80) })
export type ProjectDTO = { id: string; name: string; updatedAt: string }
// features/projects/server/queries.ts   (server-only, DAL)
export async function listProjects(): Promise<ProjectDTO[]> { const { userId } = await requireSession(); /* select explicit columns where ownerId = userId */ }
// features/projects/server/actions.ts
'use server'
export const createProject = safeAction({ schema: ProjectInput, handler: async (input, { session }) => insertProject(session.userId, input) })
// features/projects/components/project-list.tsx   (Server Component: fetches, streams, renders)
// features/projects/components/new-project-form.tsx  ('use client': useActionState + field errors + pending state)
// app/(app)/projects/page.tsx -> <Suspense fallback={<ProjectListSkeleton/>}><ProjectList/></Suspense>
```

## Configuration and environments
`lib/env.ts` validates env at boot; `.env.example` committed, `.env*` ignored; feature flags in one module; per-environment behavior only through env, never `if (host === ...)`.

## Observability and debugging
Request id middleware/header, structured JSON logs (no PII), `error.tsx` shows a digest the user can quote, server errors captured (Sentry or similar) with source maps uploaded privately, `instrumentation.ts` for tracing. Reproduction-friendly seed data and a `pnpm dev:seed` script.
