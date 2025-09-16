package simulations

import io.gatling.core.Predef._
import io.gatling.http.Predef._
import scala.concurrent.duration._

class FullApiLoadTest extends Simulation {

  // Configuração HTTP
  val httpProtocol = http
    .baseUrl("http://localhost:8000")
    .acceptHeader("application/json")
    .contentTypeHeader("application/json")

  // Feeder para gerar usuários únicos
  val userFeeder = Iterator.from(1).map(i => Map(
    "userId" -> i,
    "username" -> s"user$i",
    "password" -> "password123"
  ))

  // Cenário completo: Register -> Login -> Buy -> Sell -> Check Balance
  val fullApiScenario = scenario("Full API Load Test")
    .feed(userFeeder)
    .exec(
      // 1. Registrar usuário
      http("Register User")
        .post("/register")
        .body(StringBody("""
          {
            "username": "${username}",
            "password": "${password}"
          }
        """)).asJson
        .check(status.in(200, 201))
        .check(jsonPath("$.id").saveAs("user_id"))
    )
    .pause(1)
    .exec(
      // 2. Fazer login
      http("Login User")
        .post("/login")
        .body(StringBody("""
          {
            "username": "${username}",
            "password": "${password}"
          }
        """)).asJson
        .check(status.is(200))
        .check(jsonPath("$.access_token").saveAs("access_token"))
    )
    .pause(1)
    .exec(
      // 3. Verificar saldo inicial
      http("Check Initial Balance")
        .get("/balance")
        .header("Authorization", "Bearer ${access_token}")
        .check(status.is(200))
        .check(jsonPath("$.balance").is("1000.0"))
    )
    .pause(1)
    .exec(
      // 4. Fazer uma compra
      http("Buy Transaction")
        .post("/buy")
        .header("Authorization", "Bearer ${access_token}")
        .body(StringBody("""
          {
            "amount": 250.0
          }
        """)).asJson
        .check(status.is(200))
        .check(jsonPath("$.type").is("buy"))
        .check(jsonPath("$.amount").is("250.0"))
    )
    .pause(1)
    .exec(
      // 5. Fazer uma venda
      http("Sell Transaction")
        .post("/sell")
        .header("Authorization", "Bearer ${access_token}")
        .body(StringBody("""
          {
            "amount": 100.0
          }
        """)).asJson
        .check(status.is(200))
        .check(jsonPath("$.type").is("sell"))
        .check(jsonPath("$.amount").is("100.0"))
    )
    .pause(1)
    .exec(
      // 6. Verificar saldo final (deveria ser 850.0)
      http("Check Final Balance")
        .get("/balance")
        .header("Authorization", "Bearer ${access_token}")
        .check(status.is(200))
        .check(jsonPath("$.balance").is("850.0"))
    )

  // Configuração de injeção de usuários
  setUp(
    fullApiScenario.inject(
      rampUsers(1000).during(60.seconds)  // Teste menor mas mais completo
    )
  ).protocols(httpProtocol)
   .assertions(
     global.responseTime.max.lt(10000),    // Tempo máximo de resposta: 10s
     global.responseTime.mean.lt(2000),    // Tempo médio de resposta: 2s
     global.responseTime.percentile3.lt(5000), // 95% das requisições em menos de 5s
     global.successfulRequests.percent.gt(90)  // Taxa de sucesso > 90%
   )
}
