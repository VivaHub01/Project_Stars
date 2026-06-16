import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import universityStudentsAPI from '../../api/universityStudents';
import '../../styles/components/profile/UniversityStatus.css';

const UniversityStatus = () => {
  const [status, setStatus] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [detaching, setDetaching] = useState(false);
  const navigate = useNavigate();

  useEffect(() => {
    fetchStatus();
  }, []);

  const fetchStatus = async () => {
    try {
      setLoading(true);
      const data = await universityStudentsAPI.getUserStatus();
      setStatus(data);
    } catch (err) {
      console.error('Error fetching university status:', err);
      setError('Не удалось загрузить статус привязки');
    } finally {
      setLoading(false);
    }
  };

  const handleDetach = async () => {
    if (!window.confirm('Вы уверены, что хотите открепиться от университета? Вы потеряете доступ к приватным ивентам и проектам этого университета.')) {
      return;
    }

    try {
      setDetaching(true);
      await universityStudentsAPI.detachFromUniversity();
      await fetchStatus();
    } catch (err) {
      setError('Ошибка при откреплении от университета');
    } finally {
      setDetaching(false);
    }
  };

  const handleChooseUniversity = () => {
    navigate('/universities');
  };

  if (loading) {
    return <div className="university-status-loading">Загрузка...</div>;
  }

  if (error) {
    return <div className="university-status-error">{error}</div>;
  }

  return (
    <div className="university-status-container">
      <h3>Привязка к университету</h3>
      
      {!status.is_attached && !status.status && (
        <div className="university-status-not-attached">
          <p>Вы не привязаны ни к одному университету.</p>
          <button 
            className="university-status-btn choose-btn"
            onClick={handleChooseUniversity}
          >
            <span className="material-icons-sharp">school</span>
            Выбрать университет
          </button>
        </div>
      )}

      {status.status === 'pending' && (
        <div className="university-status-pending">
          <span className="material-icons-sharp">hourglass_empty</span>
          <div>
            <p><strong>Заявка на рассмотрении</strong></p>
            <p>Университет: {status.university_name}</p>
            <p className="status-hint">Ожидайте одобрения супервайзера</p>
          </div>
        </div>
      )}

      {status.status === 'rejected' && (
        <div className="university-status-rejected">
          <span className="material-icons-sharp">cancel</span>
          <div>
            <p><strong>Заявка отклонена</strong></p>
            <p>Университет: {status.university_name}</p>
            <button 
              className="university-status-btn choose-btn"
              onClick={handleChooseUniversity}
            >
              Выбрать другой университет
            </button>
          </div>
        </div>
      )}

      {status.is_attached && (
        <div className="university-status-attached">
          <span className="material-icons-sharp">check_circle</span>
          <div>
            <p><strong>Вы привязаны к университету</strong></p>
            <p className="university-name">{status.university_name}</p>
            <button 
              className="university-status-btn detach-btn"
              onClick={handleDetach}
              disabled={detaching}
            >
              {detaching ? 'Открепление...' : 'Открепиться'}
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default UniversityStatus;