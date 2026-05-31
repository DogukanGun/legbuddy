package com.leximap.app.ui.screens.vault

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.leximap.app.core.network.ApiResult
import com.leximap.app.domain.repository.AuthRepository
import com.leximap.app.domain.repository.JurisdictionRepository
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableSharedFlow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharedFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class VaultViewModel @Inject constructor(
    private val jurisdictionRepository: JurisdictionRepository,
    private val authRepository: AuthRepository,
) : ViewModel() {

    private val _uiState = MutableStateFlow<VaultUiState>(VaultUiState.Loading)
    val uiState: StateFlow<VaultUiState> = _uiState

    private val _logoutEvent = MutableSharedFlow<Unit>(extraBufferCapacity = 1)
    val logoutEvent: SharedFlow<Unit> = _logoutEvent

    var searchQuery = MutableStateFlow("")

    init { load() }

    fun load() {
        viewModelScope.launch {
            _uiState.value = VaultUiState.Loading
            when (val r = jurisdictionRepository.listJurisdictions()) {
                is ApiResult.Success -> _uiState.value = VaultUiState.Success(r.data)
                is ApiResult.Error   -> _uiState.value = VaultUiState.Error(r.message)
                ApiResult.Loading    -> Unit
            }
        }
    }

    fun delete(id: String) {
        viewModelScope.launch {
            jurisdictionRepository.deleteJurisdiction(id)
            load()
        }
    }

    fun logout() {
        viewModelScope.launch {
            authRepository.logout()
            _logoutEvent.emit(Unit)
        }
    }
}
