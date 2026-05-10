package com.leximap.app.ui.screens.vault

import com.leximap.app.domain.model.Jurisdiction

sealed class VaultUiState {
    object Loading : VaultUiState()
    data class Success(val jurisdictions: List<Jurisdiction>) : VaultUiState()
    data class Error(val message: String) : VaultUiState()
}
