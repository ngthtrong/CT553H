import type { ApiErrorCode } from './types';
import { msg } from '../i18n';

/** Codes produced by the client itself in addition to the codes of the contract. */
export type ClientErrorCode = ApiErrorCode | 'NETWORK' | 'ABORTED' | 'BAD_RESPONSE';

export class ApiError extends Error {
  readonly status: number;
  /** 409 CONFIRMATION_REQUIRED: what a deletion would remove (nothing was deleted). */
  readonly dependencies: Record<string, number> | null;
  readonly code: ClientErrorCode;
  readonly field: string | null;
  readonly retryAfter: number | null;
  readonly requestId: string | null;

  constructor(init: {
    status: number;
    code: ClientErrorCode;
    message: string;
    field?: string | null;
    retryAfter?: number | null;
    requestId?: string | null;
    dependencies?: Record<string, number> | null;
  }) {
    super(init.message);
    this.name = 'ApiError';
    this.status = init.status;
    this.code = init.code;
    this.field = init.field ?? null;
    this.retryAfter = init.retryAfter ?? null;
    this.requestId = init.requestId ?? null;
    this.dependencies = init.dependencies ?? null;
  }
}

/** A client-side hint per code, shown after the server message (ui-design §9). */
export const ERROR_HINTS: Partial<Record<ClientErrorCode, string>> = {
  INVALID_LENGTH: msg('A tile has exactly 28 amino acids.'),
  INVALID_CHARACTER: msg('Use only the 20 standard one-letter amino-acid codes.'),
  UNKNOWN_ACCESSION: msg('Search for the protein by gene symbol or UniProt accession.'),
  TILE_OUT_OF_RANGE: msg('Choose a tile within the range stated above.'),
  TILE_NOT_SCORABLE: msg('Choose another tile of this protein.'),
  MODEL_NOT_FOUND: msg('Open the model page to see the available models.'),
  RUN_NOT_FOUND: msg('Check that the whole link, including the part after "#", was copied.'),
  PAYLOAD_TOO_LARGE: msg('Shorten the input.'),
  NETWORK: msg('Check your connection and try again.'),
  AUTH_REQUIRED: msg('Sign in to continue.'),
  FORBIDDEN: msg('Your role in this project does not allow this; ask the owner.'),
  QUOTA_EXCEEDED: msg('Delete something you no longer need, or ask the administrator for a larger limit.'),
};
