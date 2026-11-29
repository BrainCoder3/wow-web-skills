export async function POST(req: Request) {
  const body = await req.json()
  const url = new URL(req.url).searchParams.get('next')
  return Response.redirect(url!)
}
