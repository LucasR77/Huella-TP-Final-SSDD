import { NextRequest, NextResponse } from 'next/server';
import { SESSION_COOKIE_NAME } from '@/lib/config';
import {
  buildSessionCookieOptions,
  isSecureRequest,
  isValidCsrfOrigin,
} from '@/lib/bff-security';

export async function POST(request: NextRequest) {
  if (!isValidCsrfOrigin(request.headers.get('origin'), request.nextUrl.origin)) {
    return NextResponse.json(
      {
        type: 'about:blank',
        title: 'Forbidden',
        status: 403,
        detail: 'Origen de solicitud no permitido.',
        code: 'FORBIDDEN_ORIGIN',
      },
      {
        status: 403,
        headers: { 'content-type': 'application/problem+json' },
      },
    );
  }

  const secure = isSecureRequest(request.url, request.headers.get('x-forwarded-proto'));
  const response = NextResponse.json({ authenticated: false }, { status: 200 });
  response.cookies.set(SESSION_COOKIE_NAME, '', {
    ...buildSessionCookieOptions(0, secure),
    maxAge: 0,
  });
  return response;
}

