package com.leximap.app.ui.screens.chat

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.leximap.app.core.network.ApiResult
import com.leximap.app.domain.model.ChatMessage
import com.leximap.app.domain.repository.JurisdictionRepository
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import java.util.UUID
import javax.inject.Inject

@HiltViewModel
class ChatViewModel @Inject constructor(
    private val jurisdictionRepository: JurisdictionRepository,
) : ViewModel() {

    private val _uiState = MutableStateFlow(ChatUiState())
    val uiState: StateFlow<ChatUiState> = _uiState

    var selectedJurisdictionId: String? = null

    init {
        loadJurisdictions()
    }

    fun setInitialJurisdiction(id: String) {
        if (id != "default" && id.isNotBlank()) selectedJurisdictionId = id
    }

    private fun loadJurisdictions() {
        viewModelScope.launch {
            when (val r = jurisdictionRepository.listJurisdictions()) {
                is ApiResult.Success -> {
                    _uiState.update { it.copy(jurisdictions = r.data) }
                    if (selectedJurisdictionId == null) selectedJurisdictionId = r.data.firstOrNull()?.id
                }
                else -> Unit
            }
        }
    }

    fun sendMessage(text: String) {
        val jId = selectedJurisdictionId ?: return
        if (text.isBlank()) return

        val userMsg = ChatMessage(UUID.randomUUID().toString(), text, isUser = true)
        _uiState.update { it.copy(messages = it.messages + userMsg, isLoading = true, error = null) }

        viewModelScope.launch {
            when (val r = jurisdictionRepository.query(jId, text, _uiState.value.plainEnglish)) {
                is ApiResult.Success -> _uiState.update {
                    it.copy(messages = it.messages + r.data, isLoading = false)
                }
                is ApiResult.Error -> _uiState.update {
                    it.copy(isLoading = false, error = r.message)
                }
                ApiResult.Loading -> Unit
            }
        }
    }

    fun togglePlainEnglish() = _uiState.update { it.copy(plainEnglish = !it.plainEnglish) }

    fun selectJurisdiction(jurisdictionId: String) {
        selectedJurisdictionId = jurisdictionId
        _uiState.update { it.copy(messages = emptyList()) }
    }
}
