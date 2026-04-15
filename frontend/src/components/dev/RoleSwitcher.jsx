import React, { useState, useEffect } from 'react';
import devtoolsAPI from '../../api/devtools';
import '../../styles/components/dev/RoleSwitcher.css';

const RoleSwitcher = () => {
    const [isDevMode, setIsDevMode] = useState(false);
    const [availableRoles, setAvailableRoles] = useState([]);
    const [currentRole, setCurrentRole] = useState(null);
    const [loading, setLoading] = useState(true);
    const [switchingRole, setSwitchingRole] = useState(null);

    useEffect(() => {
        initDevTools();
    }, []);

    const initDevTools = async () => {
        try {
            const isAvailable = await devtoolsAPI.isDevToolsAvailable();
            setIsDevMode(isAvailable);
            
            if (isAvailable) {
                await loadRoles();
                await loadCurrentRole();
            }
        } catch (err) {
            console.error('Error initializing dev tools:', err);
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
        }
    };

    const loadCurrentRole = async () => {
        try {
            const data = await devtoolsAPI.getMyRole();
            setCurrentRole(data.role);
        } catch (err) {
            console.error('Error loading current role:', err);
        }
    };

    const handleSwitchRole = async (newRole) => {
        if (newRole === currentRole || switchingRole) return;
        
        setSwitchingRole(newRole);
        try {
            await devtoolsAPI.switchMyRole(newRole);
            setTimeout(() => {
                window.location.reload();
            }, 100);
        } catch (err) {
            console.error('Error switching role:', err);
            setSwitchingRole(null);
        }
    };

    if (!isDevMode || loading) {
        return null;
    }

    const getRoleIcon = (role) => {
        switch(role) {
            case 'superadmin': return 'verified';
            case 'admin': return 'shield';
            case 'supervisor': return 'visibility';
            case 'user': return 'person';
            default: return 'admin_panel_settings';
        }
    };

    return (
        <div className="role-switcher-wrapper">
            <div className="role-switcher">
                {availableRoles.map(role => (
                    <span 
                        key={role}
                        className={`material-icons-sharp ${currentRole === role ? 'active' : ''}`}
                        onClick={() => handleSwitchRole(role)}
                        style={{ 
                            cursor: switchingRole === role ? 'wait' : 'pointer',
                            opacity: switchingRole === role ? 0.5 : 1
                        }}
                    >
                        {switchingRole === role ? 'autorenew' : getRoleIcon(role)}
                    </span>
                ))}
            </div>
        </div>
    );
};

export default RoleSwitcher;