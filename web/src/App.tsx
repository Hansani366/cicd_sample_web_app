import { type FormEvent, useEffect, useState } from "react";

import { addTask, deleteTask, listTasks, type Task, updateTask } from "./api";

// The pipeline sets this at build time from the Git tag or the short commit hash (FR-016).
const APP_VERSION = import.meta.env.VITE_APP_VERSION ?? "dev";
const TITLE_MAX = 200;

export default function App() {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [newTitle, setNewTitle] = useState("");
  const [editId, setEditId] = useState<number | null>(null);
  const [editTitle, setEditTitle] = useState("");

  // Run an API call. Reload the list after it. Show a short message on an error.
  async function run(action: () => Promise<unknown>) {
    setError("");
    try {
      await action();
      setTasks(await listTasks());
    } catch (e) {
      setError(e instanceof Error ? e.message : "Something went wrong.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    let active = true;
    listTasks()
      .then((list) => active && setTasks(list))
      .catch(() => active && setError("Could not load the tasks."))
      .finally(() => active && setLoading(false));
    return () => {
      active = false;
    };
  }, []);

  function onAdd(event: FormEvent) {
    event.preventDefault();
    const title = newTitle.trim();
    if (!title) return;
    run(async () => {
      await addTask(title);
      setNewTitle("");
    });
  }

  function onSaveEdit(event: FormEvent, task: Task) {
    event.preventDefault();
    const title = editTitle.trim();
    if (!title) return;
    run(async () => {
      await updateTask(task.id, { title });
      setEditId(null);
    });
  }

  function onDelete(task: Task) {
    // Ask before delete (SRS 3.9.3)
    if (window.confirm(`Delete "${task.title}"?`)) {
      run(() => deleteTask(task.id));
    }
  }

  return (
    <div className="page">
      <main>
        <h1>Task list</h1>

        <form className="add" onSubmit={onAdd}>
          <input
            aria-label="New task"
            placeholder="What do you need to do?"
            value={newTitle}
            maxLength={TITLE_MAX}
            onChange={(e) => setNewTitle(e.target.value)}
          />
          <button type="submit" disabled={!newTitle.trim()}>
            Add
          </button>
        </form>

        {error && (
          <p className="error" role="alert">
            {error}
          </p>
        )}

        {loading ? (
          <p className="muted">Loading...</p>
        ) : tasks.length === 0 ? (
          <p className="empty">No tasks yet. Add your first task above.</p>
        ) : (
          <ul className="tasks">
            {tasks.map((task) => (
              <li key={task.id} className={task.is_done ? "done" : ""}>
                <input
                  type="checkbox"
                  aria-label={`Mark "${task.title}" as done`}
                  checked={task.is_done}
                  onChange={() => run(() => updateTask(task.id, { is_done: !task.is_done }))}
                />
                {editId === task.id ? (
                  <form className="edit" onSubmit={(e) => onSaveEdit(e, task)}>
                    <input
                      aria-label="Task title"
                      value={editTitle}
                      maxLength={TITLE_MAX}
                      autoFocus
                      onChange={(e) => setEditTitle(e.target.value)}
                    />
                    <button type="submit" disabled={!editTitle.trim()}>
                      Save
                    </button>
                    <button type="button" className="plain" onClick={() => setEditId(null)}>
                      Cancel
                    </button>
                  </form>
                ) : (
                  <>
                    <span className="title">{task.title}</span>
                    <button
                      type="button"
                      className="plain"
                      onClick={() => {
                        setEditId(task.id);
                        setEditTitle(task.title);
                      }}
                    >
                      Edit
                    </button>
                    <button type="button" className="plain danger" onClick={() => onDelete(task)}>
                      Delete
                    </button>
                  </>
                )}
              </li>
            ))}
          </ul>
        )}
      </main>

      <footer>Version {APP_VERSION}</footer>
    </div>
  );
}
