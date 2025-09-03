import { useEffect, useState } from "react";
import axios from "axios";
import "./App.css";

const API_URL = "http://127.0.0.1:8000/tasks";

function App() {
  const [tasks, setTasks] = useState([]);
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");

  // Fetch tasks on load
  useEffect(() => {
    fetchTasks();
  }, []);

  const fetchTasks = () => {
    axios
      .get(API_URL)
      .then((res) => setTasks(res.data))
      .catch((err) => console.error(err));
  };

  // Create new task
  const createTask = () => {
    if (!title.trim()) return;
    const newTask = { title, description, completed: false };
    axios
      .post(API_URL, newTask)
      .then((res) => {
        setTasks([...tasks, res.data]);
        setTitle("");
        setDescription("");
      })
      .catch((err) => console.error(err));
  };

  // Toggle completed
  const toggleCompleted = (task) => {
    axios
      .put(`${API_URL}/${task.id}`, { completed: !task.completed })
      .then((res) => {
        // update the state with the updated task
        setTasks(tasks.map((t) => (t.id === task.id ? res.data : t)));
        if (res.data.completed) {
          alert(`Task "${res.data.title}" marked as completed!`);
        }
      })
      .catch((err) => console.error(err));
  };

  // Delete task
  const deleteTask = (taskId) => {
    axios
      .delete(`${API_URL}/${taskId}`)
      .then(() => {
        // remove from state
        setTasks(tasks.filter((t) => t.id !== taskId));
      })
      .catch((err) => console.error(err));
  };

  return (
    <div className="task-manager">
      <h1>Task Manager</h1>

      <div className="task-form">
        <input
          type="text"
          placeholder="New task title"
          value={title}
          onChange={(e) => setTitle(e.target.value)}
        />
        <textarea
          placeholder="Add a description (optional)"
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          rows="3"
        ></textarea>
        <button onClick={createTask}>Add Task</button>
      </div>

      <ul className="task-list">
        {tasks.map((task) => (
          <li
            key={task.id}
            className={`task-item ${task.completed ? "completed" : ""}`}
          >
            <input
              type="checkbox"
              checked={task.completed}
              onChange={() => toggleCompleted(task)}
            />
            <div className="task-details">
              <h3>{task.title}</h3>
              {task.description && <p>{task.description}</p>}
            </div>
            <button onClick={() => deleteTask(task.id)}>❌</button>
          </li>
        ))}
      </ul>
    </div>
  );
}

export default App;
