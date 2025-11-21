import React, { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import axios from 'axios';
import { useAuth } from '../context/AuthContext';
import './ExecutionsList.css';

function ExecutionsList() {
  const { token, logout, API_URL } = useAuth();
  const [executions, setExecutions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedExecution, setSelectedExecution] = useState(null);
  const navigate = useNavigate();

  useEffect(() => {
    fetchExecutions();
    const interval = setInterval(fetchExecutions, 5000); // Poll every 5 seconds
    return () => clearInterval(interval);
  }, []);

  const fetchExecutions = async () => {
    try {
      const response = await axios.get(`${API_URL}/api/v1/executions`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setExecutions(response.data.executions);
    } catch (error) {
      console.error('Error fetching executions:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleViewDetails = (execution) => {
    setSelectedExecution(execution);
  };

  const handleCancel = async (executionId) => {
    if (!window.confirm('Are you sure you want to cancel this execution?')) {
      return;
    }

    try {
      await axios.delete(`${API_URL}/api/v1/executions/${executionId}`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      fetchExecutions();
      alert('Execution cancelled successfully');
    } catch (error) {
      console.error('Error cancelling execution:', error);
      alert('Failed to cancel execution');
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
    return <div className="loading">Loading executions...</div>;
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
        <h2>Execution History</h2>
        <p className="subtitle">View and manage agent executions</p>

        {executions.length === 0 ? (
          <div className="card">
            <p className="no-data">No executions found. Start executing agents!</p>
            <Link to="/agents" className="btn btn-primary">
              Browse Agents
            </Link>
          </div>
        ) : (
          <div className="executions-list">
            {executions.map((execution) => (
              <div key={execution.id} className="execution-card">
                <div className="execution-header">
                  <div>
                    <h3>{execution.id.substring(0, 13)}...</h3>
                    <span className={`badge badge-${getStatusColor(execution.status)}`}>
                      {execution.status}
                    </span>
                  </div>
                  <div className="execution-actions">
                    <button
                      onClick={() => handleViewDetails(execution)}
                      className="btn btn-primary btn-sm"
                    >
                      View Details
                    </button>
                    {(execution.status === 'pending' || execution.status === 'running') && (
                      <button
                        onClick={() => handleCancel(execution.id)}
                        className="btn btn-danger btn-sm"
                      >
                        Cancel
                      </button>
                    )}
                  </div>
                </div>

                <div className="execution-meta">
                  <div>
                    <strong>Created:</strong> {new Date(execution.created_at).toLocaleString()}
                  </div>
                  {execution.duration_seconds && (
                    <div>
                      <strong>Duration:</strong> {execution.duration_seconds}s
                    </div>
                  )}
                  {execution.error_message && (
                    <div className="error-message">
                      <strong>Error:</strong> {execution.error_message}
                    </div>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}

        {selectedExecution && (
          <div className="modal-overlay">
            <div className="modal modal-large">
              <h3>Execution Details</h3>

              <div className="details-section">
                <div className="detail-row">
                  <strong>ID:</strong>
                  <span>{selectedExecution.id}</span>
                </div>
                <div className="detail-row">
                  <strong>Status:</strong>
                  <span className={`badge badge-${getStatusColor(selectedExecution.status)}`}>
                    {selectedExecution.status}
                  </span>
                </div>
                <div className="detail-row">
                  <strong>Created:</strong>
                  <span>{new Date(selectedExecution.created_at).toLocaleString()}</span>
                </div>
                {selectedExecution.started_at && (
                  <div className="detail-row">
                    <strong>Started:</strong>
                    <span>{new Date(selectedExecution.started_at).toLocaleString()}</span>
                  </div>
                )}
                {selectedExecution.completed_at && (
                  <div className="detail-row">
                    <strong>Completed:</strong>
                    <span>{new Date(selectedExecution.completed_at).toLocaleString()}</span>
                  </div>
                )}
                {selectedExecution.duration_seconds && (
                  <div className="detail-row">
                    <strong>Duration:</strong>
                    <span>{selectedExecution.duration_seconds} seconds</span>
                  </div>
                )}
              </div>

              <div className="details-section">
                <h4>Input Data</h4>
                <pre className="json-display">
                  {JSON.stringify(selectedExecution.input_data, null, 2)}
                </pre>
              </div>

              {selectedExecution.output_data && Object.keys(selectedExecution.output_data).length > 0 && (
                <div className="details-section">
                  <h4>Output Data</h4>
                  <pre className="json-display">
                    {JSON.stringify(selectedExecution.output_data, null, 2)}
                  </pre>
                </div>
              )}

              {selectedExecution.error_message && (
                <div className="details-section error-section">
                  <h4>Error Message</h4>
                  <pre className="error-display">{selectedExecution.error_message}</pre>
                </div>
              )}

              <div className="modal-actions">
                <button
                  onClick={() => setSelectedExecution(null)}
                  className="btn btn-secondary"
                >
                  Close
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default ExecutionsList;
