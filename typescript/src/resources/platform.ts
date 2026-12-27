/** Management-plane resources. */

import { Transport } from '../runtime/transport';

class Applications {
  constructor(private transport: Transport) {}

  async list(params?: Record<string, string>): Promise<Record<string, unknown>> {
    return this.transport.request('GET', '/api/v1/applications/', { params, platform: true });
  }

  async create(opts: { serviceId: string; [key: string]: unknown }): Promise<Record<string, unknown>> {
    const { serviceId, ...rest } = opts;
    return this.transport.request('POST', '/api/v1/applications/', {
      json: { service_id: serviceId, ...rest },
      platform: true,
    });
  }

  async get(applicationId: string): Promise<Record<string, unknown>> {
    return this.transport.request('GET', `/api/v1/applications/${applicationId}/`, { platform: true });
  }
}

class Credentials {
  constructor(private transport: Transport) {}

  async list(params?: Record<string, string>): Promise<Record<string, unknown>> {
    return this.transport.request('GET', '/api/v1/credentials/', { params, platform: true });
  }

  async create(opts: {
    applicationId: string;
    /** Restrict this key to IPv4/IPv6 addresses or CIDRs. Null and [] mean unrestricted. */
    allowed_ips?: string[] | null;
    [key: string]: unknown;
  }): Promise<Record<string, unknown>> {
    const { applicationId, ...rest } = opts;
    return this.transport.request('POST', '/api/v1/credentials/', {
      json: { application_id: applicationId, ...rest },
      platform: true,
    });
  }

  async rotate(credentialId: string): Promise<Record<string, unknown>> {
    return this.transport.request('POST', `/api/v1/credentials/${credentialId}/rotate/`, { platform: true });
  }

  async delete(credentialId: string): Promise<Record<string, unknown>> {
    return this.transport.request('DELETE', `/api/v1/credentials/${credentialId}/`, { platform: true });
  }
}

const SCOPED_TOKEN_PATH = '/api/v1/platform-tokens/scoped/';

class AccountTokens {
  constructor(private transport: Transport) {}

  async grantableScopes(): Promise<Record<string, unknown>> {
    return this.transport.request('GET', SCOPED_TOKEN_PATH, { platform: true });
  }

  /** Issue a scoped personal token. Treat the response as a secret. */
  async createScoped(scopes: string[]): Promise<Record<string, unknown>> {
    return this.transport.request('POST', SCOPED_TOKEN_PATH, { json: { scopes }, platform: true, retry: false });
  }

  async me(): Promise<Record<string, unknown>> {
    return this.transport.request('GET', '/api/v1/platform-tokens/me/', { platform: true });
  }
}

class Models {
  constructor(private transport: Transport) {}

  async list(params?: Record<string, string>): Promise<Record<string, unknown>> {
    return this.transport.request('GET', '/api/v1/models/', { params, platform: true });
  }
}

class Config {
  constructor(private transport: Transport) {}

  async get(): Promise<Record<string, unknown>> {
    return this.transport.request('GET', '/api/v1/config/', { platform: true });
  }
}

class Documents {
  constructor(private transport: Transport) {}

  async navigation(params?: Record<string, string> | URLSearchParams): Promise<Record<string, unknown>> {
    const query = new URLSearchParams(params);
    query.set('view', 'navigation');
    return this.transport.request('GET', '/api/v1/documents/', { params: query, platform: true });
  }
}

export class Platform {
  readonly applications: Applications;
  readonly credentials: Credentials;
  readonly accountTokens: AccountTokens;
  readonly models: Models;
  readonly config: Config;
  readonly documents: Documents;

  constructor(transport: Transport) {
    this.applications = new Applications(transport);
    this.credentials = new Credentials(transport);
    this.accountTokens = new AccountTokens(transport);
    this.models = new Models(transport);
    this.config = new Config(transport);
    this.documents = new Documents(transport);
  }
}
