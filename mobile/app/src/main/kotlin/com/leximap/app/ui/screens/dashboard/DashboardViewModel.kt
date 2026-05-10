package com.leximap.app.ui.screens.dashboard

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.leximap.app.core.network.ApiResult
import com.leximap.app.domain.model.Alert
import com.leximap.app.domain.model.RiskLevel
import com.leximap.app.domain.repository.JurisdictionRepository
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class DashboardViewModel @Inject constructor(
    private val jurisdictionRepository: JurisdictionRepository,
) : ViewModel() {

    private val _uiState = MutableStateFlow<DashboardUiState>(DashboardUiState.Loading)
    val uiState: StateFlow<DashboardUiState> = _uiState

    init {
        load()
    }

    fun load() {
        viewModelScope.launch {
            _uiState.value = DashboardUiState.Loading
            when (val result = jurisdictionRepository.listJurisdictions()) {
                is ApiResult.Success -> _uiState.value = DashboardUiState.Success(
                    jurisdictions = result.data,
                    alerts = sampleAlerts(),
                )
                is ApiResult.Error -> _uiState.value = DashboardUiState.Error(result.message)
                ApiResult.Loading  -> Unit
            }
        }
    }

    fun createJurisdiction(name: String) {
        viewModelScope.launch {
            jurisdictionRepository.createJurisdiction(name, null)
            load()
        }
    }

    private fun sampleAlerts() = listOf(
        Alert("1", "Contract Deadline", "NDA renewal due in 3 days", RiskLevel.HIGH, "2026-05-13"),
        Alert("2", "Clause Review", "Liability clause flagged", RiskLevel.MEDIUM, "2026-05-10"),
        Alert("3", "Scrape Complete", "EU jurisdiction updated", RiskLevel.LOW, "2026-05-09"),
    )
}
