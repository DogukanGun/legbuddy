package com.leximap.app.ui.screens.analysis

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.leximap.app.core.network.ApiResult
import com.leximap.app.domain.model.Clause
import com.leximap.app.domain.model.RiskLevel
import com.leximap.app.domain.repository.JurisdictionRepository
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import java.util.UUID
import javax.inject.Inject

@HiltViewModel
class AnalysisViewModel @Inject constructor(
    private val jurisdictionRepository: JurisdictionRepository,
) : ViewModel() {

    private val _uiState = MutableStateFlow<AnalysisUiState>(AnalysisUiState.Loading)
    val uiState: StateFlow<AnalysisUiState> = _uiState

    fun load(jurisdictionId: String, ingestId: String) {
        viewModelScope.launch {
            // Query the document for a structured analysis
            when (val r = jurisdictionRepository.query(jurisdictionId, "Analyze this document and identify all clauses with risk levels", false)) {
                is ApiResult.Success -> {
                    val msg = r.data
                    _uiState.value = AnalysisUiState.Success(
                        clauses   = parseClauses(msg.content),
                        rawText   = msg.content,
                        citations = msg.citations,
                    )
                }
                is ApiResult.Error -> _uiState.value = AnalysisUiState.Error(r.message)
                ApiResult.Loading  -> Unit
            }
        }
    }

    fun togglePlainEnglish() {
        val s = _uiState.value as? AnalysisUiState.Success ?: return
        _uiState.update { s.copy(plainEnglish = !s.plainEnglish) }
    }

    private fun parseClauses(text: String): List<Clause> {
        // Split response into rough clauses for demo purposes
        return text.split("\n\n").filter { it.isNotBlank() }.mapIndexed { i, para ->
            val risk = when {
                para.contains("risk", ignoreCase = true) || para.contains("liabilit", ignoreCase = true) -> RiskLevel.HIGH
                para.contains("may", ignoreCase = true) || para.contains("should", ignoreCase = true)    -> RiskLevel.MEDIUM
                else -> RiskLevel.LOW
            }
            Clause(id = UUID.randomUUID().toString(), text = para.trim(), riskLevel = risk, section = "§${i + 1}")
        }
    }
}
