package com.leximap.app.data.remote.api

import com.leximap.app.data.remote.dto.search.SearchRequestDto
import com.leximap.app.data.remote.dto.search.SearchResponseDto
import retrofit2.Response
import retrofit2.http.Body
import retrofit2.http.POST

interface SearchApiService {
    @POST("api/search")
    suspend fun search(@Body request: SearchRequestDto): Response<SearchResponseDto>
}
