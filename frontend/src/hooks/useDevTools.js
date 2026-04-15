import { useState, useEffect } from 'react';
import devtoolsAPI from '../api/devtools';

const useDevTools = () => {
    const [isDevMode, setIsDevMode] = useState(false);
    const [availableRoles, setAvailableRoles] = useState([]);
    const [currentRole, setCurrentRole] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    useEffect(() => {
        initDevTools();
    }, []);

    const initDevTools = async () => {
        try {
            setLoading(true);
            const isAvailable = await devtoolsAPI.isDevToolsAvailable();
            setIsDevMode(isAvailable);
            
            if (isAvailable) {
                await loadRoles();
                await loadCurrentRole();
            }
        } catch (err) {
            console.error('Error initializing dev tools:', err);
            setError(err);
        } finally {
            setLoading(false);
        }
    };

    const loadRoles = async () => {
        try {
            const data = await devtoolsAPI.getAvailableRoles();
            setAvailableRoles(data.available_roles);
        } catch (err) {
            console.error('Error loading roles:', err);
            setError(err);
        }
    };

    const loadCurrentRole = async () => {
        try {
            const data = await devtoolsAPI.getMyRole();
            setCurrentRole(data.role);
        } catch (err) {
            console.error('Error loading current role:', err);
            setError(err);
        }
    };

    const switchRole = async (newRole) => {
        try {
            setLoading(true);
            const result = await devtoolsAPI.switchMyRole(newRole);
            setCurrentRole(result.new_role);
            
            // Сохраняем результат для показа уведомления
            return { success: true, data: result };
        } catch (err) {
            console.error('Error switching role:', err);
            return { success: false, error: err.response?.data?.detail || err.message };
        } finally {
            setLoading(false);
        }
    };

    const refresh = async () => {
        await loadRoles();
        await loadCurrentRole();
    };

    return {
        isDevMode,
        availableRoles,
        currentRole,
        loading,
        error,
        switchRole,
        refresh
    };
};

export default useDevTools;