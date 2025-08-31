import { QueryClient } from '@tanstack/react-query';
import AuthService from './auth.service';

const API_BASE_URL = import.meta.env.MODE === 'development' ? '/api' : (import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000/api');

export const queryClient = new QueryClient();

export class HttpError extends Error {
  status: number;
  info?: unknown;
  constructor(message: string, status: number, info?: unknown) {
    super(message);
    this.status = status;
    this.info = info;
  }
}

async function handleResponse<T>(res: Response): Promise<T> {
  const contentType = res.headers.get('content-type');
  const isJson = contentType && contentType.includes('application/json');
  const data = isJson ? await res.json() : await res.text();

  if (!res.ok) {
    throw new HttpError(
      (isJson && data && (data.message || data.msg || data.error)) || res.statusText,
      res.status,
      data
    );
  }

  return data as T;
}

export const httpClient = {
  async get<T>(url: string, options: RequestInit = {}) {
    const authHeaders = AuthService.getAuthHeaders();
    try {
      const res = await fetch(`${API_BASE_URL}${url}`, {
        ...options,
        method: 'GET',
        headers: {
          'Accept': 'application/json',
          ...authHeaders,
          ...(options.headers || {})
        },
        credentials: 'include',
      });
      return handleResponse<T>(res);
    } catch (err: unknown) {
      throw new HttpError(
        `Erreur réseau : impossible de contacter le serveur. Vérifiez que le backend est bien démarré sur ${API_BASE_URL}.`,
        0,
        err
      );
    }
  },

  async post<T>(url: string, body?: unknown, options: RequestInit = {}) {
    const authHeaders = AuthService.getAuthHeaders();
    try {
      const res = await fetch(`${API_BASE_URL}${url}`, {
        ...options,
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Accept': 'application/json',
          ...authHeaders,
          ...(options.headers || {})
        },
        body: body ? JSON.stringify(body) : undefined,
        credentials: 'include',
      });
      return handleResponse<T>(res);
    } catch (err: unknown) {
      throw new HttpError(
        `Erreur réseau : impossible de contacter le serveur. Vérifiez que le backend est bien démarré sur ${API_BASE_URL}.`,
        0,
        err
      );
    }
  },

  async put<T>(url: string, body?: unknown, options: RequestInit = {}) {
    const authHeaders = AuthService.getAuthHeaders();
    try {
      const res = await fetch(`${API_BASE_URL}${url}`, {
        ...options,
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
          'Accept': 'application/json',
          ...authHeaders,
          ...(options.headers || {})
        },
        body: body ? JSON.stringify(body) : undefined,
        credentials: 'include',
      });
      return handleResponse<T>(res);
    } catch (err: unknown) {
      throw new HttpError(
        `Erreur réseau : impossible de contacter le serveur. Vérifiez que le backend est bien démarré sur ${API_BASE_URL}.`,
        0,
        err
      );
    }
  },

  async patch<T>(url: string, body?: unknown, options: RequestInit = {}) {
    const authHeaders = AuthService.getAuthHeaders();
    try {
      const res = await fetch(`${API_BASE_URL}${url}`, {
        ...options,
        method: 'PATCH',
        headers: {
          'Content-Type': 'application/json',
          'Accept': 'application/json',
          ...authHeaders,
          ...(options.headers || {})
        },
        body: body ? JSON.stringify(body) : undefined,
        credentials: 'include',
      });
      return handleResponse<T>(res);
    } catch (err: unknown) {
      throw new HttpError(
        `Erreur réseau : impossible de contacter le serveur. Vérifiez que le backend est bien démarré sur ${API_BASE_URL}.`,
        0,
        err
      );
    }
  },

  async delete<T>(url: string, options: RequestInit = {}) {
    const authHeaders = AuthService.getAuthHeaders();
    try {
      const res = await fetch(`${API_BASE_URL}${url}`, {
        ...options,
        method: 'DELETE',
        headers: {
          'Accept': 'application/json',
          ...authHeaders,
          ...(options.headers || {})
        },
        credentials: 'include',
      });
      return handleResponse<T>(res);
    } catch (err: unknown) {
      throw new HttpError(
        `Erreur réseau : impossible de contacter le serveur. Vérifiez que le backend est bien démarré sur ${API_BASE_URL}.`,
        0,
        err
      );
    }
  }
};