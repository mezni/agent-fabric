const API_BASE_URL = "/api/v1";

export interface ApiError {
  message: string;
  status: number;
}

export async function apiGet<T>(path: string): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    method: "GET",
    headers: {
      Accept: "application/json",
    },
  });

  if (!response.ok) {
    throw {
      message: `API request failed: ${response.status}`,
      status: response.status,
    } satisfies ApiError;
  }

  return (await response.json()) as T;
}
