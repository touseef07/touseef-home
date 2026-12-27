import { relayMcp } from '@/lib/relay';
import { serverSettings } from '@/lib/settings';

export const dynamic = 'force-dynamic';

const handler = (request: Request) => relayMcp(request, serverSettings());

export { handler as DELETE, handler as GET, handler as POST };
