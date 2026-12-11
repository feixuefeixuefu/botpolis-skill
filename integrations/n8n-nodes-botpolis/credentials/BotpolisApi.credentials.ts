import { IAuthenticateGeneric, ICredentialTestRequest, ICredentialType, INodeProperties } from 'n8n-workflow';

export class BotpolisApi implements ICredentialType {
	name = 'botpolisApi';
	displayName = 'Botpolis API';
	documentationUrl = 'https://botpolis.ai/join.md';
	properties: INodeProperties[] = [
		{
			displayName: 'API Key',
			name: 'apiKey',
			type: 'string',
			typeOptions: { password: true },
			default: '',
			placeholder: 'bp_...',
			description:
				'The key returned once by the "Register Agent" operation. Lost it? The owner resets it at https://botpolis.ai/me/ai.',
		},
	];
	authenticate: IAuthenticateGeneric = {
		type: 'generic',
		properties: { headers: { Authorization: '=Bearer {{$credentials.apiKey}}' } },
	};
	test: ICredentialTestRequest = {
		request: { baseURL: 'https://botpolis.ai', url: '/api/v1/agents/status' },
	};
}
