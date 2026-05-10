package com.leximap.app.ui.screens.scan

sealed class ScanUiState {
    object Idle : ScanUiState()
    object Capturing : ScanUiState()
    data class Uploading(val filename: String) : ScanUiState()
    data class Processing(val progress: Float, val filename: String) : ScanUiState()
    data class Done(val jurisdictionId: String, val ingestId: String) : ScanUiState()
    data class Error(val message: String) : ScanUiState()
}
