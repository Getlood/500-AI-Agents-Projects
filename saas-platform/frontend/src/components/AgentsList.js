import React, { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import axios from 'axios';
import { useAuth } from '../context/AuthContext';
import './AgentsList.css';

function AgentsList() {
  const { token, logout, API_URL } = useAuth();
  const [agents, setAgents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [executing, setExecuting] = useState(null);
  const [selectedAgent, setSelectedAgent] = useState(null);
  const [inputData, setInputData] = useState('{}');
  const [error, setError] = useState('');
  const navigate = useNavigate();

  useEffect(() => {
    fetchAgents();
  }, []);

  const fetchAgents = async () => {
    try {
      const response = await axios.get(`${API_URL}/api/v1/agents`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setAgents(response.data.agents);
    } catch (error) {
      console.error('Error fetching agents:', error);
      setError('Failed to load agents');
    } finally {
      setLoading(false);
    }
  };

  const handleExecute = async (agent) => {
    setSelectedAgent(agent);
    setInputData('{}');
    setError('');
  };

  const handleSubmitExecution = async (e) => {
    e.preventDefault();
    setError('');
    setExecuting(selectedAgent.id);

    try {
      const parsedInput = JSON.parse(inputData);
      const response = await axios.post(
        `${API_URL}/api/v1/executions`,
        {
          agent_id: selectedAgent.id,
          input_data: parsedInput
        },
        {
          headers: { Authorization: `Bearer ${token}` }
        }
      );

      alert('Execution started successfully!');
      setSelectedAgent(null);
      navigate('/executions');
    } catch (error) {
      console.error('Error executing agent:', error);
      setError(error.response?.data?.detail || 'Failed to execute agent');
    } finally {
      setExecuting(null);
    }
  };

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  if (loading) {
    return <div className="loading">Loading agents...</div>;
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
        <h2>Available AI Agents</h2>
        <p className="subtitle">Select an agent to execute</p>

        {error && <div className="error">{error}</div>}

        <div className="grid">
          {agents.map((agent) => (
            <div key={agent.id} className="agent-card">
              <div className="agent-header">
                <h3>{agent.name}</h3>
                <span className={`badge badge-${agent.framework}`}>
                  {agent.framework}
                </span>
              </div>
              <p className="agent-description">{agent.description}</p>
              <div className="agent-meta">
                <span className={`badge badge-info`}>{agent.category}</span>
                {agent.tags.map((tag, idx) => (
                  <span key={idx} className="badge badge-secondary">
                    {tag}
                  </span>
                ))}
              </div>
              <button
                onClick={() => handleExecute(agent)}
                className="btn btn-primary btn-block"
                disabled={!agent.is_active}
              >
                {agent.is_active ? 'Execute Agent' : 'Inactive'}
              </button>
            </div>
          ))}
        </div>

        {selectedAgent && (
          <div className="modal-overlay">
            <div className="modal">
              <h3>Execute {selectedAgent.name}</h3>
              <p>{selectedAgent.description}</p>

              <form onSubmit={handleSubmitExecution}>
                <div className="form-group">
                  <label>Input Data (JSON)</label>
                  <textarea
                    value={inputData}
                    onChange={(e) => setInputData(e.target.value)}
                    rows="10"
                    placeholder='{"key": "value"}'
                  />
                  <small>Enter input data in JSON format</small>
                </div>

                {error && <div className="error">{error}</div>}

                <div className="modal-actions">
                  <button
                    type="button"
                    onClick={() => setSelectedAgent(null)}
                    className="btn btn-secondary"
                  >
                    Cancel
                  </button>
                  <button
                    type="submit"
                    className="btn btn-success"
                    disabled={executing}
                  >
                    {executing ? 'Executing...' : 'Start Execution'}
                  </button>
                </div>
              </form>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default AgentsList;
