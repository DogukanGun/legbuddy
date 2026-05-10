package com.leximap.app.ui.screens.dashboard

import com.leximap.app.domain.model.Alert
import com.leximap.app.domain.model.Jurisdiction

sealed class DashboardUiState {
    object Loading : DashboardUiState()
    data class Success(
        val jurisdictions: List<Jurisdiction>,
        val alerts: List<Alert>,
    ) : DashboardUiState()
    data class Error(val message: String) : DashboardUiState()
}
