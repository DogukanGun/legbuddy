package com.leximap.app.data.repository

import com.leximap.app.core.datastore.AuthTokenDataStore
import com.leximap.app.core.network.ApiResult
import com.leximap.app.core.network.safeApiCall
import com.leximap.app.data.remote.api.AuthApiService
import com.leximap.app.data.remote.dto.auth.LoginRequestDto
import com.leximap.app.data.remote.dto.auth.RegisterRequestDto
import com.leximap.app.domain.model.User
import com.leximap.app.domain.repository.AuthRepository
import javax.inject.Inject

class AuthRepositoryImpl @Inject constructor(
    private val api: AuthApiService,
    private val tokenDataStore: AuthTokenDataStore,
) : AuthRepository {

    override suspend fun register(email: String, password: String, username: String): ApiResult<Unit> =
        safeApiCall { api.register(RegisterRequestDto(email, password, username)) }

    override suspend fun login(username: String, password: String): ApiResult<String> {
        val result = safeApiCall { api.login(LoginRequestDto(email = username, password = password)) }
        return when (result) {
            is ApiResult.Success -> {
                tokenDataStore.saveToken(result.data.accessToken)
                ApiResult.Success(result.data.accessToken)
            }
            is ApiResult.Error -> result
            ApiResult.Loading -> ApiResult.Loading
        }
    }

    override suspend fun me(): ApiResult<User> {
        val result = safeApiCall { api.me() }
        return when (result) {
            is ApiResult.Success -> ApiResult.Success(
                User(result.data.id, result.data.email, result.data.username)
            )
            is ApiResult.Error -> result
            ApiResult.Loading -> ApiResult.Loading
        }
    }

    override suspend fun logout() = tokenDataStore.clearToken()
}
