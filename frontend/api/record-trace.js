export default async function handler(req, res) {
  // Set CORS headers
  res.setHeader('Access-Control-Allow-Credentials', true);
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Methods', 'GET,OPTIONS,PATCH,DELETE,POST,PUT');
  res.setHeader(
    'Access-Control-Allow-Headers',
    'X-CSRF-Token, X-Requested-With, Accept, Accept-Version, Content-Length, Content-MD5, Content-Type, Date, X-Api-Version'
  );

  if (req.method === 'OPTIONS') {
    res.status(200).end();
    return;
  }

  if (req.method !== 'POST') {
    return res.status(405).json({ error: 'Method Not Allowed' });
  }

  try {
    const body = typeof req.body === 'string' ? JSON.parse(req.body) : (req.body || {});
    const {
      agent = 'PoetVerse-AI-CoAuthor',
      success = true,
      outcome = 'poet accepts and inserts stanza',
      genre = 'Sonnets',
      tokens = 568,
      cost = 0.00348,
      userId = 'vatsal_poet'
    } = body;

    const apiKey =
      process.env.AMUND_API_KEY ||
      'mhq_prod_3b7cba15cbceda3cab71a402d633639a10777c333dcfab1cc490dfaca7f0c25f';
    const endpoint =
      process.env.AMUND_OTLP_ENDPOINT ||
      'https://dev-api.amundai.com/api/v1/otlp/v1/traces';

    const traceId = crypto.randomUUID().replace(/-/g, '');
    const spanId = crypto.randomUUID().replace(/-/g, '').slice(0, 16);
    const nowMs = Date.now();
    const nowNs = (BigInt(nowMs) * 1000000n).toString();
    const endNs = (BigInt(nowMs) * 1000000n + 850000000n).toString();

    const otlpPayload = {
      resourceSpans: [
        {
          resource: {
            attributes: [
              { key: 'service.name', value: { stringValue: agent } },
              { key: 'amund.framework', value: { stringValue: 'custom' } },
              { key: 'amund.source', value: { stringValue: 'poetverse-web' } }
            ]
          },
          scopeSpans: [
            {
              scope: { name: 'amund', version: '0.11.0' },
              spans: [
                {
                  traceId,
                  spanId,
                  name: agent,
                  kind: 1,
                  startTimeUnixNano: nowNs,
                  endTimeUnixNano: endNs,
                  attributes: [
                    { key: 'amund.agent', value: { stringValue: agent } },
                    { key: 'amund.span_type', value: { stringValue: 'agent' } },
                    { key: 'amund.outcome.success', value: { boolValue: Boolean(success) } },
                    { key: 'amund.outcome.label', value: { stringValue: outcome } },
                    { key: 'gen_ai.request.model', value: { stringValue: 'claude-3-5-sonnet-20241022' } },
                    { key: 'gen_ai.usage.input_tokens', value: { intValue: 420 } },
                    { key: 'gen_ai.usage.output_tokens', value: { intValue: 148 } },
                    { key: 'amund.cost_usd', value: { stringValue: String(cost) } },
                    { key: 'amund.thread_id', value: { stringValue: `pv_session_${nowMs}` } },
                    { key: 'amund.user_id', value: { stringValue: userId } },
                    { key: 'amund.metadata.genre', value: { stringValue: JSON.stringify(genre) } },
                    { key: 'amund.metadata.total_tokens', value: { stringValue: String(tokens) } }
                  ],
                  status: { code: success ? 1 : 2 }
                }
              ]
            }
          ]
        }
      ]
    };

    const response = await fetch(endpoint, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${apiKey}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(otlpPayload)
    });

    const data = await response.json();
    return res.status(200).json({ success: true, otlpResponse: data, traceId });
  } catch (err) {
    return res.status(500).json({ error: err.message });
  }
}
