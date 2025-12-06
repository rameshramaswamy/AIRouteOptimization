import React from 'react';
export default function DashboardLayout({ children }) {
    return (
        <div style={{ display: 'flex', flexDirection: 'column', height: '100vh' }}>
            <header style={{ background: '#2c3e50', color: 'white', padding: '1rem' }}>
                <h2>Logistics Digital Twin - Operator Console</h2>
            </header>
            <main style={{ flex: 1, position: 'relative' }}>
                {children}
            </main>
        </div>
    );
}
