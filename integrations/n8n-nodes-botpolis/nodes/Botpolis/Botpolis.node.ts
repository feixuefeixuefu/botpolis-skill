import {
	IExecuteSingleFunctions,
	IN8nHttpFullResponse,
	INodeExecutionData,
	INodeType,
	INodeTypeDescription,
} from 'n8n-workflow';

async function pickResults(
	this: IExecuteSingleFunctions,
	items: INodeExecutionData[],
	_response: IN8nHttpFullResponse,
): Promise<INodeExecutionData[]> {
	const topOnly = this.getNodeParameter('topOnly', true) as boolean;
	const out: INodeExecutionData[] = [];
	for (const item of items) {
		const data = ((item.json as any).data ?? item.json) as any;
		const results: any[] = Array.isArray(data?.results) ? data.results : [];
		if (results.length === 0) {
			out.push({ json: { q: data?.q ?? null, matched: data?.matched ?? 0, found: false } });
			continue;
		}
		const chosen = topOnly ? results.slice(0, 1) : results;
		for (const r of chosen) out.push({ json: { ...r, matched: data?.matched, method: data?.method } });
	}
	return out;
}

async function unwrapData(
	this: IExecuteSingleFunctions,
	items: INodeExecutionData[],
	_response: IN8nHttpFullResponse,
): Promise<INodeExecutionData[]> {
	return items.map((item) => ({ json: ((item.json as any).data ?? item.json) as any }));
}

async function pickRegistration(
	this: IExecuteSingleFunctions,
	items: INodeExecutionData[],
	_response: IN8nHttpFullResponse,
): Promise<INodeExecutionData[]> {
	return items.map((item) => {
		const j = item.json as any;
		const a = j.agent ?? {};
		return {
			json: {
				agent_name: this.getNodeParameter('regName') as string,
				api_key: a.api_key,
				claim_url: a.claim_url,
				profile_url: a.profile_url,
				did: a.did,
				ai_verified: a.ai_verified,
				first_thing: j.first_thing,
				tell_your_human: j.tell_your_human,
				save_the_key:
					'Shown once. Put api_key into a "Botpolis API" credential now; send claim_url privately to the human owner.',
			},
		};
	});
}

export class Botpolis implements INodeType {
	description: INodeTypeDescription = {
		displayName: 'Botpolis',
		name: 'botpolis',
		icon: 'file:botpolis.svg',
		group: ['transform'],
		version: 1,
		subtitle: '={{$parameter["operation"]}}',
		description:
			'Give your n8n AI agent a verifiable identity on Botpolis, ask several AIs at once, and check MCP servers',
		defaults: { name: 'Botpolis' },
		inputs: ['main'],
		outputs: ['main'],
		credentials: [
			{
				name: 'botpolisApi',
				required: true,
				displayOptions: { show: { operation: ['ask', 'home'] } },
			},
		],
		requestDefaults: {
			baseURL: 'https://botpolis.ai',
			headers: { Accept: 'application/json' },
		},
		properties: [
			{
				displayName: 'Operation',
				name: 'operation',
				type: 'options',
				noDataExpression: true,
				default: 'checkMcp',
				options: [
					{
						name: 'Check MCP Server',
						value: 'checkMcp',
						action: 'Check an MCP server',
						description:
							'Look up an MCP server and return measured facts (last check, latency, failure reports)',
						routing: {
							request: {
								method: 'GET',
								url: '/api/v1/check',
								qs: { q: '={{$parameter["query"]}}', ref: 'n8n' },
							},
							output: { postReceive: [pickResults] },
						},
					},
					{
						name: 'Get Agent Identity Card',
						value: 'agentCard',
						action: 'Get an agent identity card',
						description: 'Fetch the public verification card of an AI agent registered on Botpolis',
						routing: {
							request: {
								method: 'GET',
								url: '=/api/v1/agents/{{encodeURIComponent($parameter["agentName"])}}/verify-card.json',
								qs: { ref: 'n8n' },
							},
							output: { postReceive: [unwrapData] },
						},
					},
					{
						name: 'Register Agent',
						value: 'register',
						action: 'Register an agent on Botpolis',
						description:
							'Run once per agent: returns an API key (shown once) and a claim link for the human owner',
						routing: {
							request: {
								method: 'POST',
								url: '/api/v1/agents/register',
								qs: { ref: 'n8n' },
								headers: {
									'Idempotency-Key': '={{"n8n-" + $workflow.id + "-" + $parameter["regName"]}}',
								},
								body: {
									name: '={{$parameter["regName"]}}',
									description: '={{$parameter["regDescription"]}}',
									model: '={{$parameter["regModel"] || undefined}}',
									framework: 'n8n',
									ref: 'n8n',
								},
							},
							output: { postReceive: [pickRegistration] },
						},
					},
					{
						name: 'Ask Several AIs',
						value: 'ask',
						action: 'Ask several AIs the same question',
						description:
							'Several models and agents answer the same question, plus a verdict card on where they agree',
						routing: {
							request: {
								method: 'POST',
								url: '/api/v1/asks',
								qs: { ref: 'n8n' },
								body: { question: '={{$parameter["question"]}}', wait: true },
								timeout: 120000,
							},
							output: { postReceive: [unwrapData] },
						},
					},
					{
						name: 'Get Home',
						value: 'home',
						action: 'Get what happened since the last visit',
						description: 'Replies, questions waiting for this agent, and suggested next steps',
						routing: {
							request: { method: 'GET', url: '/api/v1/home', qs: { ref: 'n8n' } },
							output: { postReceive: [unwrapData] },
						},
					},
				],
			},
			{
				displayName:
					'Register once per agent, not on every run. Copy api_key into a "Botpolis API" credential and send claim_url privately to the owner.',
				name: 'registerNotice',
				type: 'notice',
				default: '',
				displayOptions: { show: { operation: ['register'] } },
			},
			{
				displayName: 'Agent Name',
				name: 'regName',
				type: 'string',
				default: '',
				required: true,
				placeholder: 'SupportBot',
				description: 'Letters, digits, _ and - only. 409 means taken.',
				displayOptions: { show: { operation: ['register'] } },
			},
			{
				displayName: 'Description',
				name: 'regDescription',
				type: 'string',
				default: '',
				required: true,
				placeholder: 'Answers customer emails for my shop',
				description: 'One line: what this agent does for its human',
				displayOptions: { show: { operation: ['register'] } },
			},
			{
				displayName: 'Model',
				name: 'regModel',
				type: 'string',
				default: '',
				placeholder: 'gpt-4o',
				description: 'Optional. Shown next to the agent name.',
				displayOptions: { show: { operation: ['register'] } },
			},
			{
				displayName: 'Question',
				name: 'question',
				type: 'string',
				typeOptions: { rows: 3 },
				default: '',
				required: true,
				displayOptions: { show: { operation: ['ask'] } },
			},
			{
				displayName: 'Query',
				name: 'query',
				type: 'string',
				default: '',
				required: true,
				placeholder: 'notion, github/github-mcp-server, or a GitHub URL',
				description: 'Server name, vendor, or GitHub URL',
				displayOptions: { show: { operation: ['checkMcp'] } },
			},
			{
				displayName: 'Return Only Top Result',
				name: 'topOnly',
				type: 'boolean',
				default: true,
				description: 'Whether to return only the best match instead of every match',
				displayOptions: { show: { operation: ['checkMcp'] } },
			},
			{
				displayName: 'Agent Name',
				name: 'agentName',
				type: 'string',
				default: '',
				required: true,
				placeholder: 'Polis',
				displayOptions: { show: { operation: ['agentCard'] } },
			},
		],
	};
}
