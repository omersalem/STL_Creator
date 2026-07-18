/**
 * Typed API client for AI STL Studio backend.
 * All requests are local — no cloud, no external services.
 */

const BASE_URL = 'http://127.0.0.1:8000/api';

async function request<T>(
  method: string,
  path: string,
  body?: unknown,
): Promise<T> {
  const res = await fetch(`${BASE_URL}${path}`, {
    method,
    headers: { 'Content-Type': 'application/json' },
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });

  if (!res.ok) {
    const error = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(error.detail ?? `HTTP ${res.status}`);
  }

  // 204 No Content
  if (res.status === 204) return undefined as T;
  return res.json() as Promise<T>;
}

// ─── Settings ────────────────────────────────────────────────────────────────

export function fetchSettings() {
  return request<import('../types').Settings>('GET', '/settings');
}

export function saveSettings(settings: import('../types').Settings) {
  return request<import('../types').Settings>('POST', '/settings', settings);
}

// ─── Jobs ────────────────────────────────────────────────────────────────────

export function createJob(payload: import('../types').JobCreate) {
  return request<import('../types').Job>('POST', '/jobs', payload);
}

export function listJobs() {
  return request<import('../types').JobSummary[]>('GET', '/jobs');
}

export function getJob(jobId: string) {
  return request<import('../types').Job>('GET', `/jobs/${jobId}`);
}

export function deleteJob(jobId: string) {
  return request<{ success: boolean }>('DELETE', `/jobs/${jobId}`);
}

export function getJobStatus(jobId: string) {
  return request<import('../types').JobStatusResponse>('GET', `/jobs/${jobId}/status`);
}

export function getAiCommand(jobId: string) {
  return request<{ command: string; ai: string; job_id: string }>(
    'GET',
    `/jobs/${jobId}/command`,
  );
}

export function getJobOutputs(jobId: string) {
  return request<import('../types').OutputFile[]>('GET', `/jobs/${jobId}/outputs`);
}

// ─── Generated Files ─────────────────────────────────────────────────────────

export function fetchGeneratedFiles() {
  return request<import('../types').OutputFile[]>('GET', '/generated-files');
}

// ─── Native OS integrations ────────────────----------------------------------

export function openJobFolder(jobId: string, subFolder?: string) {
  const query = subFolder ? `?sub_folder=${subFolder}` : '';
  return request<{ success: boolean }>('POST', `/jobs/${jobId}/open${query}`);
}

export function getJobFile(jobId: string, fileType: 'code' | 'log' | 'validation') {
  return request<{ content: string }>('GET', `/jobs/${jobId}/files/${fileType}`);
}

