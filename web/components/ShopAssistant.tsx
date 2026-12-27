'use client';

import { AiConnect } from '@tensorpass/aiconnect';
import { AiChatPopup, AiConnectProvider } from '@tensorpass/aiconnect-react';
import '@tensorpass/aiconnect-react/styles.css';
import { useState } from 'react';
import { GUARDS, SUGGESTIONS, SYSTEM_PROMPT, TOOL_LABELS } from '@/lib/assistant';

const createClient = () => new AiConnect({
  siteKey: process.env.NEXT_PUBLIC_TENSORPASS_SITE_KEY || undefined,
  signInCallback: '/aiconnect/callback',
});

export default function ShopAssistant() {
  const [client] = useState(createClient);
  return (
    <AiConnectProvider client={client}>
      <AiChatPopup
        mcp="/api/mcp"
        system={SYSTEM_PROMPT}
        guards={GUARDS}
        suggestions={SUGGESTIONS}
        toolLabels={TOOL_LABELS}
        title="Ask Touseef Home"
        intro="What are you looking for?"
        placeholder="Ask about products, delivery or returns"
        launcherLabel="Ask the shop assistant"
        footer={(
          <span>
            Demo shop. An AI service answers, and free answers may be used to train AI models. Please share
            no personal details.
          </span>
        )}
        credit
      />
    </AiConnectProvider>
  );
}
