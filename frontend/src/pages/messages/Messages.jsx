import React, { useState, useEffect, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import messagesAPI from '../../api/messages';
import applicationAPI from '../../api/application';
import projectsAPI from '../../api/projects';
import usersAPI from '../../api/users';
import useRoleCheck from '../../hooks/useRoleCheck';
import '../../styles/pages/messages/messages.css';

const Messages = () => {
    const navigate = useNavigate();
    const [messages, setMessages] = useState([]);
    const [filteredMessages, setFilteredMessages] = useState([]);
    const [unreadCount, setUnreadCount] = useState(0);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [success, setSuccess] = useState(null);
    const [activeFilter, setActiveFilter] = useState('all');
    const [actionLoading, setActionLoading] = useState(null);
    const [selectedMessage, setSelectedMessage] = useState(null);
    const [replyText, setReplyText] = useState('');
    const [replyLoading, setReplyLoading] = useState(false);
    const [rejectModal, setRejectModal] = useState(null);
    const [rejectComment, setRejectComment] = useState('');
    const [reviewModal, setReviewModal] = useState(null);
    const [reviewComment, setReviewComment] = useState('');
    const [showCompose, setShowCompose] = useState(false);
    const [composeData, setComposeData] = useState({
        recipientQuery: '',
        recipient: null,
        title: '',
        body: ''
    });
    const [searchResults, setSearchResults] = useState([]);
    const [searchLoading, setSearchLoading] = useState(false);
    const [sending, setSending] = useState(false);

    const { isSuperVisor, isLoading: roleLoading } = useRoleCheck();

    const fetchMessages = useCallback(async () => {
        try {
            setLoading(true);
            const data = await messagesAPI.getMyMessages();
            setMessages(data.messages);
            setFilteredMessages(data.messages);
            setUnreadCount(data.unread_count);
        } catch (err) {
            console.error('Error fetching messages:', err);
            setError('Failed to load messages');
        } finally {
            setLoading(false);
        }
    }, []);

    useEffect(() => {
        fetchMessages();
    }, [fetchMessages]);

    useEffect(() => {
        if (activeFilter === 'all') {
            setFilteredMessages(messages);
        } else if (activeFilter === 'unread') {
            setFilteredMessages(messages.filter(m => m.status === 'unread'));
        } else {
            setFilteredMessages(messages.filter(m => m.message_type === activeFilter));
        }
    }, [activeFilter, messages]);

    const updateUnreadCount = () => {
        window.dispatchEvent(new Event('updateUnreadCount'));
    };

    const handleMarkAsRead = async (messageId) => {
        try {
            await messagesAPI.markAsRead(messageId);
            setMessages(prev => prev.map(msg => 
                msg.id === messageId ? { ...msg, status: 'read' } : msg
            ));
            setUnreadCount(prev => Math.max(0, prev - 1));
            if (selectedMessage && selectedMessage.id === messageId) {
                setSelectedMessage(prev => ({ ...prev, status: 'read' }));
            }
            updateUnreadCount();
        } catch (err) {
            console.error('Error marking message as read:', err);
        }
    };

    const handleMarkAllAsRead = async () => {
        try {
            await messagesAPI.markAllAsRead();
            setMessages(prev => prev.map(msg => ({ ...msg, status: 'read' })));
            setUnreadCount(0);
            if (selectedMessage) {
                setSelectedMessage(prev => ({ ...prev, status: 'read' }));
            }
            setSuccess('All messages marked as read');
            setTimeout(() => setSuccess(null), 3000);
            updateUnreadCount();
        } catch (err) {
            console.error('Error marking all messages as read:', err);
            setError('Failed to mark messages as read');
        }
    };

    const handleApproveApplication = async (message, e) => {
        if (e) e.stopPropagation();
        try {
            setActionLoading(message.id);
            await applicationAPI.reviewApplication(
                message.university_slug,
                message.accelerator_slug,
                message.related_entity_id,
                { status: 'approved', comment: 'Approved' }
            );
            
            setMessages(prev => prev.map(msg => 
                msg.id === message.id 
                    ? { ...msg, status: 'read', message_type: 'application_approved' } 
                    : msg
            ));
            
            if (selectedMessage && selectedMessage.id === message.id) {
                setSelectedMessage(prev => ({ 
                    ...prev, status: 'read', message_type: 'application_approved' 
                }));
            }
            
            setUnreadCount(prev => Math.max(0, prev - 1));
            setSuccess('Application approved successfully');
            setTimeout(() => setSuccess(null), 3000);
            updateUnreadCount();
        } catch (err) {
            console.error('Error approving application:', err);
            setError(err.response?.data?.detail || 'Failed to approve application');
            setTimeout(() => setError(null), 3000);
        } finally {
            setActionLoading(null);
        }
    };

    const handleRejectClick = (message, e) => {
        if (e) e.stopPropagation();
        setRejectModal(message);
        setRejectComment('');
    };

    const handleRejectConfirm = async () => {
        if (!rejectModal) return;
        
        try {
            setActionLoading(rejectModal.id);
            await applicationAPI.reviewApplication(
                rejectModal.university_slug,
                rejectModal.accelerator_slug,
                rejectModal.related_entity_id,
                { status: 'rejected', comment: rejectComment || 'Rejected' }
            );
            
            setMessages(prev => prev.map(msg => 
                msg.id === rejectModal.id 
                    ? { ...msg, status: 'read', message_type: 'application_rejected' } 
                    : msg
            ));
            
            if (selectedMessage && selectedMessage.id === rejectModal.id) {
                setSelectedMessage(prev => ({ 
                    ...prev, status: 'read', message_type: 'application_rejected' 
                }));
            }
            
            setRejectModal(null);
            setUnreadCount(prev => Math.max(0, prev - 1));
            setSuccess('Application rejected');
            setTimeout(() => setSuccess(null), 3000);
            updateUnreadCount();
        } catch (err) {
            console.error('Error rejecting application:', err);
            setError(err.response?.data?.detail || 'Failed to reject application');
            setTimeout(() => setError(null), 3000);
        } finally {
            setActionLoading(null);
        }
    };

    const handleApproveStage = async (message, e) => {
        if (e) e.stopPropagation();
        try {
            setActionLoading(message.id);
            await projectsAPI.reviewStage(message.related_entity_id, {
                status: 'approved',
                comment: 'Stage approved'
            });
            
            setMessages(prev => prev.map(msg => 
                msg.id === message.id 
                    ? { ...msg, status: 'read', message_type: 'stage_completed' } 
                    : msg
            ));
            
            if (selectedMessage && selectedMessage.id === message.id) {
                setSelectedMessage(prev => ({ 
                    ...prev, status: 'read', message_type: 'stage_completed' 
                }));
            }
            
            setUnreadCount(prev => Math.max(0, prev - 1));
            setSuccess('Stage approved successfully');
            setTimeout(() => setSuccess(null), 3000);
            updateUnreadCount();
        } catch (err) {
            console.error('Error approving stage:', err);
            setError(err.response?.data?.detail || 'Failed to approve stage');
            setTimeout(() => setError(null), 3000);
        } finally {
            setActionLoading(null);
        }
    };

    const handleRejectStageClick = (message, e) => {
        if (e) e.stopPropagation();
        setReviewModal(message);
        setReviewComment('');
    };

    const handleRejectStageConfirm = async () => {
        if (!reviewModal) return;
        
        try {
            setActionLoading(reviewModal.id);
            await projectsAPI.reviewStage(reviewModal.related_entity_id, {
                status: 'rejected',
                comment: reviewComment || 'Stage returned for revision'
            });
            
            setMessages(prev => prev.map(msg => 
                msg.id === reviewModal.id 
                    ? { ...msg, status: 'read', message_type: 'stage_rejected' } 
                    : msg
            ));
            
            if (selectedMessage && selectedMessage.id === reviewModal.id) {
                setSelectedMessage(prev => ({ 
                    ...prev, status: 'read', message_type: 'stage_rejected' 
                }));
            }
            
            setReviewModal(null);
            setUnreadCount(prev => Math.max(0, prev - 1));
            setSuccess('Stage returned for revision');
            setTimeout(() => setSuccess(null), 3000);
            updateUnreadCount();
        } catch (err) {
            console.error('Error rejecting stage:', err);
            setError(err.response?.data?.detail || 'Failed to reject stage');
            setTimeout(() => setError(null), 3000);
        } finally {
            setActionLoading(null);
        }
    };

    const handleOpenStageReview = (message, e) => {
        if (e) e.stopPropagation();
        navigate(`/projects/${message.related_entity_id}/review`);
    };

    const handleOpenMessage = (message) => {
        setSelectedMessage(message);
        setReplyText('');
        if (message.status === 'unread') {
            handleMarkAsRead(message.id);
        }
    };

    const handleCloseMessage = () => {
        setSelectedMessage(null);
        setReplyText('');
    };

    const handleSendReply = async () => {
        if (!replyText.trim() || !selectedMessage || !selectedMessage.sender_id) return;
        
        try {
            setReplyLoading(true);
            await messagesAPI.sendMessage({
                recipient_id: selectedMessage.sender_id,
                title: `Re: ${selectedMessage.title}`,
                body: replyText.trim(),
                message_type: 'direct'
            });
            setReplyText('');
            setSuccess('Reply sent successfully');
            setTimeout(() => setSuccess(null), 3000);
        } catch (err) {
            console.error('Error sending reply:', err);
            setError('Failed to send reply');
            setTimeout(() => setError(null), 3000);
        } finally {
            setReplyLoading(false);
        }
    };

    const handleSearchRecipients = async (query) => {
        setComposeData(prev => ({ ...prev, recipientQuery: query }));
        if (query.length < 2) {
            setSearchResults([]);
            return;
        }
        
        try {
            setSearchLoading(true);
            const data = await usersAPI.searchUsersUp(query);
            setSearchResults(data.slice(0, 5));
        } catch (err) {
            console.error('Error searching users:', err);
        } finally {
            setSearchLoading(false);
        }
    };

    const handleSelectRecipient = (user) => {
        setComposeData(prev => ({ 
            ...prev, recipient: user, recipientQuery: formatUserName(user)
        }));
        setSearchResults([]);
    };

    const handleSendMessage = async () => {
        if (!composeData.recipient || !composeData.title.trim() || !composeData.body.trim()) return;
        
        try {
            setSending(true);
            await messagesAPI.sendMessage({
                recipient_id: composeData.recipient.id,
                title: composeData.title.trim(),
                body: composeData.body.trim(),
                message_type: 'direct'
            });
            
            setShowCompose(false);
            setComposeData({ recipientQuery: '', recipient: null, title: '', body: '' });
            setSuccess('Message sent successfully!');
            setTimeout(() => setSuccess(null), 3000);
        } catch (err) {
            setError(err.response?.data?.detail || 'Failed to send message');
            setTimeout(() => setError(null), 3000);
        } finally {
            setSending(false);
        }
    };

    const getMessageIcon = (type) => {
        const icons = {
            application_submitted: 'send',
            application_approved: 'task_alt',
            application_rejected: 'cancel',
            stage_completed: 'task_alt',
            stage_review: 'rate_review',
            stage_rejected: 'cancel',
            project_created: 'rocket_launch',
            direct: 'mail'
        };
        return icons[type] || 'notifications';
    };

    const getMessageTypeClass = (type) => {
        const classes = {
            application_submitted: 'submitted',
            application_approved: 'approved',
            application_rejected: 'rejected',
            stage_completed: 'completed',
            stage_review: 'review',
            stage_rejected: 'rejected',
            project_created: 'project',
            direct: 'direct'
        };
        return classes[type] || 'default';
    };

    const getMessageTypeLabel = (type) => {
        const labels = {
            application_submitted: 'New Application',
            application_approved: 'Application Approved',
            application_rejected: 'Application Rejected',
            stage_completed: 'Stage Completed',
            stage_review: 'Stage Review',
            stage_rejected: 'Stage Rejected',
            project_created: 'Project Created',
            direct: 'Message'
        };
        return labels[type] || 'Notification';
    };

    const formatDate = (dateString) => {
        const date = new Date(dateString);
        return date.toLocaleDateString('ru-RU', {
            day: 'numeric', month: 'long', year: 'numeric', hour: '2-digit', minute: '2-digit'
        });
    };

    const formatShortDate = (dateString) => {
        const date = new Date(dateString);
        const now = new Date();
        const diff = now - date;
        const minutes = Math.floor(diff / 60000);
        const hours = Math.floor(diff / 3600000);
        const days = Math.floor(diff / 86400000);
        if (minutes < 1) return 'Just now';
        if (minutes < 60) return `${minutes}m ago`;
        if (hours < 24) return `${hours}h ago`;
        if (days < 7) return `${days}d ago`;
        return date.toLocaleDateString('ru-RU', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' });
    };

    const formatUserName = (user) => {
        if (user.name) {
            let fullName = '';
            if (user.surname) fullName += user.surname + ' ';
            fullName += user.name;
            if (user.patronymic) fullName += ' ' + user.patronymic;
            return fullName.trim();
        }
        return user.email?.split('@')[0] || '';
    };

    const filters = [
        { key: 'all', label: 'All', icon: 'inbox' },
        { key: 'unread', label: 'Unread', icon: 'mark_email_unread' },
        { key: 'application_submitted', label: 'Applications', icon: 'send' },
        { key: 'application_approved', label: 'Approved', icon: 'task_alt' },
        { key: 'application_rejected', label: 'Rejected', icon: 'cancel' },
        { key: 'stage_review', label: 'Reviews', icon: 'rate_review' },
        { key: 'stage_completed', label: 'Stage Completed', icon: 'task_alt' },
        { key: 'stage_rejected', label: 'Stage Rejected', icon: 'cancel' },
        { key: 'direct', label: 'Direct', icon: 'mail' }
    ];

    if (loading || roleLoading) {
        return (
            <div className="profile-loading">
                <div className="loading-spinner"></div>
                <p>Loading messages...</p>
            </div>
        );
    }

    return (
        <div className="messages-page">
            {rejectModal && (
                <div className="modal-overlay" onClick={() => setRejectModal(null)}>
                    <div className="modal-content reject-modal" onClick={(e) => e.stopPropagation()}>
                        <div className="modal-header">
                            <h3>Reject Application</h3>
                            <button className="modal-close" onClick={() => setRejectModal(null)}>
                                <span className="material-icons-sharp">close</span>
                            </button>
                        </div>
                        <div className="modal-body">
                            <p className="modal-description">Are you sure you want to reject this application?</p>
                            <textarea className="university-edit-textarea" placeholder="Enter rejection reason (optional)..." value={rejectComment} onChange={(e) => setRejectComment(e.target.value)} rows="4" />
                        </div>
                        <div className="modal-actions">
                            <button className="profile-cancel-btn" onClick={() => setRejectModal(null)}>Cancel</button>
                            <button className="profile-save-btn" onClick={handleRejectConfirm} disabled={actionLoading === rejectModal.id}>
                                {actionLoading === rejectModal.id ? 'Rejecting...' : 'Reject Application'}
                            </button>
                        </div>
                    </div>
                </div>
            )}

            {reviewModal && (
                <div className="modal-overlay" onClick={() => setReviewModal(null)}>
                    <div className="modal-content review-modal" onClick={(e) => e.stopPropagation()}>
                        <div className="modal-header">
                            <h3>Return Stage for Revision</h3>
                            <button className="modal-close" onClick={() => setReviewModal(null)}>
                                <span className="material-icons-sharp">close</span>
                            </button>
                        </div>
                        <div className="modal-body">
                            <p className="modal-description">Explain what needs to be improved in this stage:</p>
                            <textarea className="university-edit-textarea" placeholder="Enter revision notes..." value={reviewComment} onChange={(e) => setReviewComment(e.target.value)} rows="4" />
                        </div>
                        <div className="modal-actions">
                            <button className="profile-cancel-btn" onClick={() => setReviewModal(null)}>Cancel</button>
                            <button className="profile-save-btn" onClick={handleRejectStageConfirm} disabled={actionLoading === reviewModal.id}>
                                {actionLoading === reviewModal.id ? 'Sending...' : 'Return for Revision'}
                            </button>
                        </div>
                    </div>
                </div>
            )}

            {showCompose && (
                <div className="modal-overlay" onClick={() => setShowCompose(false)}>
                    <div className="modal-content compose-modal" onClick={(e) => e.stopPropagation()}>
                        <div className="modal-header">
                            <h3>New Message</h3>
                            <button className="modal-close" onClick={() => setShowCompose(false)}>
                                <span className="material-icons-sharp">close</span>
                            </button>
                        </div>
                        <div className="modal-body">
                            <div className="compose-field">
                                <label>To:</label>
                                <div className="recipient-search">
                                    <input type="text" placeholder="Search by name or email..." value={composeData.recipientQuery} onChange={(e) => handleSearchRecipients(e.target.value)} className="form-input" />
                                    {searchLoading && <span className="search-spinner"></span>}
                                    {searchResults.length > 0 && (
                                        <div className="search-results-dropdown">
                                            {searchResults.map(user => (
                                                <div key={user.id} className="search-result-item" onClick={() => handleSelectRecipient(user)}>
                                                    <span className="material-icons-sharp">person</span>
                                                    <div>
                                                        <span className="search-result-name">{formatUserName(user)}</span>
                                                        <span className="search-result-email">{user.email}</span>
                                                    </div>
                                                </div>
                                            ))}
                                        </div>
                                    )}
                                </div>
                                {composeData.recipient && (
                                    <div className="selected-recipient">
                                        <span className="material-icons-sharp">task_alt</span>
                                        <span>{formatUserName(composeData.recipient)} ({composeData.recipient.email})</span>
                                    </div>
                                )}
                            </div>
                            <div className="compose-field">
                                <label>Subject:</label>
                                <input type="text" placeholder="Message subject..." value={composeData.title} onChange={(e) => setComposeData(prev => ({ ...prev, title: e.target.value }))} className="form-input" />
                            </div>
                            <div className="compose-field">
                                <label>Message:</label>
                                <textarea placeholder="Write your message..." value={composeData.body} onChange={(e) => setComposeData(prev => ({ ...prev, body: e.target.value }))} className="form-textarea" rows="6" />
                            </div>
                        </div>
                        <div className="modal-actions">
                            <button className="profile-cancel-btn" onClick={() => setShowCompose(false)}>Cancel</button>
                            <button className="profile-save-btn" onClick={handleSendMessage} disabled={sending || !composeData.recipient || !composeData.title.trim() || !composeData.body.trim()}>
                                {sending ? 'Sending...' : 'Send Message'}
                            </button>
                        </div>
                    </div>
                </div>
            )}

            <div className="messages-container">
                {success && (
                    <div className="profile-success-message">
                        <span className="material-icons-sharp">task_alt</span>
                        <p>{success}</p>
                    </div>
                )}
                {error && (
                    <div className="profile-error-message">
                        <span className="material-icons-sharp">error</span>
                        <p>{error}</p>
                        <button onClick={() => setError(null)} className="close-error"><span className="material-icons-sharp">close</span></button>
                    </div>
                )}

                <div className="messages-header">
                    <div className="messages-header-left">
                        <h2>Messages</h2>
                        {unreadCount > 0 && <span className="messages-unread-badge">{unreadCount} unread</span>}
                    </div>
                    <div className="messages-header-actions">
                        <button className="profile-edit-btn" onClick={() => setShowCompose(true)}>
                            <span className="material-icons-sharp">edit</span>Compose
                        </button>
                        <button className="messages-mark-all-btn" onClick={handleMarkAllAsRead}>
                            <span className="material-icons-sharp">done_all</span>Mark all as read
                        </button>
                    </div>
                </div>

                <div className="messages-filters">
                    {filters.map(filter => {
                        const count = filter.key === 'all' ? messages.length 
                            : filter.key === 'unread' ? messages.filter(m => m.status === 'unread').length
                            : messages.filter(m => m.message_type === filter.key).length;
                        return (
                            <button key={filter.key} className={`messages-filter-btn ${activeFilter === filter.key ? 'active' : ''}`} onClick={() => setActiveFilter(filter.key)}>
                                <span className="material-icons-sharp">{filter.icon}</span>
                                {filter.label}
                                {count > 0 && <span className="filter-count">{count}</span>}
                            </button>
                        );
                    })}
                </div>

                <div className="messages-layout">
                    <div className={`messages-list-panel ${selectedMessage ? 'has-detail' : ''}`}>
                        {filteredMessages.length === 0 ? (
                            <div className="messages-empty">
                                <span className="material-icons-sharp">inbox</span>
                                <h3>No messages</h3>
                                <p>{activeFilter === 'all' ? "You don't have any messages yet" : `No ${activeFilter === 'unread' ? 'unread' : activeFilter.replace('_', ' ')} messages`}</p>
                            </div>
                        ) : (
                            <div className="messages-list">
                                {filteredMessages.map(message => (
                                    <div key={message.id} className={`message-card ${message.status === 'unread' ? 'unread' : ''} ${getMessageTypeClass(message.message_type)} ${selectedMessage?.id === message.id ? 'selected' : ''}`} onClick={() => handleOpenMessage(message)}>
                                        <div className="message-icon">
                                            <span className="material-icons-sharp">{getMessageIcon(message.message_type)}</span>
                                        </div>
                                        <div className="message-content">
                                            <div className="message-header">
                                                <span className={`message-type-badge ${getMessageTypeClass(message.message_type)}`}>{getMessageTypeLabel(message.message_type)}</span>
                                                <span className="message-date">{formatShortDate(message.created_at)}</span>
                                            </div>
                                            <h4 className="message-title">{message.title}</h4>
                                            <p className="message-body">{message.body}</p>
                                        </div>
                                        <div className="message-actions" onClick={(e) => e.stopPropagation()}>
                                            {isSuperVisor && message.message_type === 'stage_review' && message.related_entity_type === 'project' && (
                                                <>
                                                    <button className="message-action-btn review" onClick={(e) => handleOpenStageReview(message, e)} title="Open Review Page">
                                                        <span className="material-icons-sharp">rate_review</span>
                                                    </button>
                                                    <button className="message-action-btn approve" onClick={(e) => handleApproveStage(message, e)} disabled={actionLoading === message.id} title="Approve Stage">
                                                        {actionLoading === message.id ? <span className="mini-spinner"></span> : <span className="material-icons-sharp">check</span>}
                                                    </button>
                                                    <button className="message-action-btn reject" onClick={(e) => handleRejectStageClick(message, e)} disabled={actionLoading === message.id} title="Return for Revision">
                                                        <span className="material-icons-sharp">close</span>
                                                    </button>
                                                </>
                                            )}
                                            {message.status === 'unread' && <span className="message-unread-dot"></span>}
                                        </div>
                                    </div>
                                ))}
                            </div>
                        )}
                    </div>

                    {selectedMessage && (
                        <div className="message-detail-panel">
                            <div className="message-detail-header">
                                <button className="message-detail-back" onClick={handleCloseMessage}>
                                    <span className="material-icons-sharp">arrow_back</span>
                                </button>
                                <h3>{selectedMessage.title}</h3>
                                <button className="message-detail-close" onClick={handleCloseMessage}>
                                    <span className="material-icons-sharp">close</span>
                                </button>
                            </div>
                            <div className="message-detail-content">
                                <div className={`message-detail-type ${getMessageTypeClass(selectedMessage.message_type)}`}>
                                    <span className="material-icons-sharp">{getMessageIcon(selectedMessage.message_type)}</span>
                                    <span>{getMessageTypeLabel(selectedMessage.message_type)}</span>
                                </div>
                                <div className="message-detail-meta">
                                    <span className="message-detail-date">
                                        <span className="material-icons-sharp">schedule</span>
                                        {formatDate(selectedMessage.created_at)}
                                    </span>
                                </div>
                                <div className="message-detail-body">
                                    <p>{selectedMessage.body}</p>
                                </div>

                                {isSuperVisor && selectedMessage.message_type === 'stage_review' && selectedMessage.related_entity_type === 'project' && (
                                    <div className="message-detail-actions">
                                        <button className="message-detail-action-btn review" onClick={(e) => handleOpenStageReview(selectedMessage, e)}>
                                            <span className="material-icons-sharp">rate_review</span>Open Review Page
                                        </button>
                                        <button className="message-detail-action-btn approve" onClick={(e) => handleApproveStage(selectedMessage, e)} disabled={actionLoading === selectedMessage.id}>
                                            <span className="material-icons-sharp">task_alt</span>
                                            {actionLoading === selectedMessage.id ? 'Approving...' : 'Approve Stage'}
                                        </button>
                                        <button className="message-detail-action-btn reject" onClick={(e) => handleRejectStageClick(selectedMessage, e)} disabled={actionLoading === selectedMessage.id}>
                                            <span className="material-icons-sharp">edit</span>Return for Revision
                                        </button>
                                    </div>
                                )}

                                {selectedMessage.message_type !== 'stage_review' && (
                                    <div className="message-detail-status">
                                        <span className={`status-badge ${selectedMessage.message_type === 'application_approved' || selectedMessage.message_type === 'stage_completed' ? 'active' : 'inactive'}`}>
                                            {selectedMessage.message_type === 'application_approved' ? 'Approved' : 
                                             selectedMessage.message_type === 'application_rejected' ? 'Rejected' :
                                             selectedMessage.message_type === 'stage_completed' ? 'Approved' :
                                             selectedMessage.message_type === 'stage_rejected' ? 'Rejected' : 'Processed'}
                                        </span>
                                    </div>
                                )}
                            </div>

                            {selectedMessage.sender_id && (
                                <div className="message-detail-reply">
                                    <textarea className="message-reply-input" placeholder="Write a reply..." value={replyText} onChange={(e) => setReplyText(e.target.value)} rows="3" />
                                    <button className="message-reply-send-btn" onClick={handleSendReply} disabled={!replyText.trim() || replyLoading}>
                                        {replyLoading ? <span className="mini-spinner"></span> : <><span className="material-icons-sharp">send</span>Send Reply</>}
                                    </button>
                                </div>
                            )}
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
};

export default Messages;