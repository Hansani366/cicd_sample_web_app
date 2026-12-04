// Calls to the task API. Nginx sends /api to the backend (FR-029).

export type Task = {
  id: number;
  title: string;
  is_done: boolean;
  created_at: string;
  updated_at: string;
};

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`/api${path}`, {
    ...init,
    headers: { "Content-Type": "application/json" },
  });
  if (!response.ok) {
    throw new Error(`The server answered ${response.status}.`);
  }
  return (response.status === 204 ? undefined : await response.json()) as T;
}

export const listTasks = () => request<Task[]>("/tasks");

export const addTask = (title: string) =>
  request<Task>("/tasks", { method: "POST", body: JSON.stringify({ title }) });

export const updateTask = (id: number, change: { title?: string; is_done?: boolean }) =>
  request<Task>(`/tasks/${id}`, { method: "PATCH", body: JSON.stringify(change) });

export const deleteTask = (id: number) => request<void>(`/tasks/${id}`, { method: "DELETE" });
