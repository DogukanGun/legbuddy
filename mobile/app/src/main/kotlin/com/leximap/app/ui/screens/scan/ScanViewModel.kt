package com.leximap.app.ui.screens.scan

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.leximap.app.core.network.ApiResult
import com.leximap.app.domain.repository.JurisdictionRepository
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class ScanViewModel @Inject constructor(
    private val jurisdictionRepository: JurisdictionRepository,
) : ViewModel() {

    private val _uiState = MutableStateFlow<ScanUiState>(ScanUiState.Idle)
    val uiState: StateFlow<ScanUiState> = _uiState

    private val _jurisdictions = MutableStateFlow<List<com.leximap.app.domain.model.Jurisdiction>>(emptyList())
    val jurisdictions: StateFlow<List<com.leximap.app.domain.model.Jurisdiction>> = _jurisdictions

    var selectedJurisdictionId: String? = null

    init {
        loadJurisdictions()
    }

    private fun loadJurisdictions() {
        viewModelScope.launch {
            when (val r = jurisdictionRepository.listJurisdictions()) {
                is ApiResult.Success -> {
                    _jurisdictions.value = r.data
                    selectedJurisdictionId = r.data.firstOrNull()?.id
                }
                else -> Unit
            }
        }
    }

    fun onImageCaptured(bytes: ByteArray, filename: String) {
        val jId = selectedJurisdictionId ?: return
        viewModelScope.launch {
            _uiState.value = ScanUiState.Uploading(filename)
            when (val r = jurisdictionRepository.ingestPdf(jId, bytes, filename)) {
                is ApiResult.Success -> pollStatus(jId, r.data, filename)
                is ApiResult.Error   -> _uiState.value = ScanUiState.Error(r.message)
                ApiResult.Loading    -> Unit
            }
        }
    }

    private suspend fun pollStatus(jurisdictionId: String, ingestId: String, filename: String) {
        while (true) {
            when (val r = jurisdictionRepository.ingestStatus(jurisdictionId, ingestId)) {
                is ApiResult.Success -> {
                    val status = r.data
                    when {
                        status.isDone  -> { _uiState.value = ScanUiState.Done(jurisdictionId, ingestId); return }
                        status.isError -> { _uiState.value = ScanUiState.Error(status.message ?: "Processing failed"); return }
                        else           -> _uiState.value = ScanUiState.Processing(status.progress, filename)
                    }
                }
                is ApiResult.Error -> { _uiState.value = ScanUiState.Error(r.message); return }
                ApiResult.Loading  -> Unit
            }
            delay(1500)
        }
    }

    fun reset() { _uiState.value = ScanUiState.Idle }
}
