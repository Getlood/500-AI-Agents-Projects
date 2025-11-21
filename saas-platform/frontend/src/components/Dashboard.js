import React, { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import axios from 'axios';
import { useAuth } from '../context/AuthContext';
import './Dashboard.css';

function Dashboard() {
  const { user, logout, token, API_URL } = useAuth();
  const [stats, setStats] = useState({
    totalAgents: 0,
    activeAgents: 0,
    totalExecutions: 0,
    recentExecutions: []
  });
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchStats = async () => {
    try {
      const [agentsRes, executionsRes] = await Promise.all([
        axios.get(`${API_URL}/api/v1/agents`, {
          headers: { Authorization: `Bearer ${token}` }
        }),
        axios.get(`${API_URL}/api/v1/executions?limit=5`, {
          headers: { Authorization: `Bearer ${token}` }
        })
      ]);

      setStats({
        totalAgents: agentsRes.data.total,
        activeAgents: agentsRes.data.agents.filter(a => a.is_active).length,
        totalExecutions: executionsRes.data.total,
        recentExecutions: executionsRes.data.executions
      });
    } catch (error) {
      console.error('Error fetching stats:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const getStatusColor = (status) => {
    const colors = {
      pending: 'warning',
      running: 'info',
      completed: 'success',
      failed: 'danger',
      cancelled: 'secondary',
      timeout: 'danger'
    };
    return colors[status] || 'secondary';
  };

  if (loading) {
    return <div className="loading">Loading...</div>;
  }

  return (
    <div>
      <nav className="navbar">
        <h1>AI Agents SaaS Platform</h1>
        <div>
          <Link to="/dashboard">Dashboard</Link>
          <Link to="/agents">Agents</Link>
          <Link to="/executions">Executions</Link>
          <button onClick={handleLogout} className="btn btn-secondary">
            Logout
          </button>
        </div>
      </nav>

      <div className="container">
        <div className="welcome-section">
          <h2>Welcome, {user?.full_name || user?.email}!</h2>
          <p>Manage and execute AI agents on demand</p>
        </div>

        <div className="stats-grid">
          <div className="stat-card">
            <h3>{stats.totalAgents}</h3>
            <p>Total Agents</p>
          </div>
          <div className="stat-card">
            <h3>{stats.activeAgents}</h3>
            <p>Active Agents</p>
          </div>
          <div className="stat-card">
            <h3>{stats.totalExecutions}</h3>
            <p>Total Executions</p>
          </div>
        </div>

        <div className="card">
          <div className="card-header">Recent Executions</div>
          {stats.recentExecutions.length > 0 ? (
            <table className="table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Status</th>
                  <th>Created At</th>
                  <th>Duration</th>
                </tr>
              </thead>
              <tbody>
                {stats.recentExecutions.map((execution) => (
                  <tr key={execution.id}>
                    <td>{execution.id.substring(0, 8)}...</td>
                    <td>
                      <span className={`badge badge-${getStatusColor(execution.status)}`}>
                        {execution.status}
                      </span>
                    </td>
                    <td>{new Date(execution.created_at).toLocaleString()}</td>
                    <td>{execution.duration_seconds ? `${execution.duration_seconds}s` : '-'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            <p className="no-data">No executions yet</p>
          )}
        </div>

        <div className="action-buttons">
          <Link to="/agents" className="btn btn-primary">
            Browse Agents
          </Link>
          <Link to="/executions" className="btn btn-secondary">
            View All Executions
          </Link>
        </div>
      </div>
    </div>
  );
}

export default Dashboard;
