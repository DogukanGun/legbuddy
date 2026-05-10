package com.leximap.app.ui.screens.analysis

import com.leximap.app.domain.model.Clause
import com.leximap.app.domain.model.Citation

sealed class AnalysisUiState {
    object Loading : AnalysisUiState()
    data class Success(
        val clauses: List<Clause>,
        val rawText: String,
        val citations: List<Citation>,
        val plainEnglish: Boolean = false,
    ) : AnalysisUiState()
    data class Error(val message: String) : AnalysisUiState()
}
