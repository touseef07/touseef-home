'use client';

import { finishSignIn } from '@tensorpass/aiconnect/callback';
import { useEffect } from 'react';

export function SignInReturn() {
  useEffect(() => {
    finishSignIn();
  }, []);
  return <p>Signing you in…</p>;
}
