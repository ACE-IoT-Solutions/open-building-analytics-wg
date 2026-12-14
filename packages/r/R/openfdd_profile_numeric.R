.oba_source_error <- function(code, message, path = "") {
  condition <- structure(
    list(message = message, call = NULL, code = code, path = path),
    class = c("oba_source_error", "error", "condition")

  )
  stop(condition)
}

.oba_source_num <- function(coefficient, scale = 0) {
  coefficient <- .oba_source_big(coefficient)
  if (
    !is.numeric(scale) || length(scale) != 1 || is.na(scale) || scale < 0 || scale >
      16383 || scale != floor(scale)
  ) {
    .oba_source_error("invalid_scale", "Unsupported scale")
  }
  digits <- nchar(.oba_source_big_text(.oba_source_big_abs(coefficient)))
  if (digits > 4096 || (digits == 4096 && .oba_source_big_cmp(
    .oba_source_big_abs(coefficient), .oba_source_coefficient_limit()
  ) > 0)) {
    .oba_source_error("numeric_profile_limit", "Coefficient exceeds codec work bound")
  }
  list(c = coefficient, scale = scale)
}

.oba_source_num_parse <- function(text) {
  if (
    !is.character(text) || length(text) != 1 || nchar(text) > 20000 || !grepl(
      "^[+-]?([0-9]+([.][0-9]*)?|[.][0-9]+)([eE][+-]?[0-9]+)?$",
      text

    ) || grepl("[^0-9eE+.-]", text)
  ) {
    .oba_source_error("invalid_numeric_text", "Invalid decimal literal")
  }
  parts <- strsplit(text, "[eE]")[[1]]
  if (length(parts) == 2 && nchar(sub("^[+-]", "", parts[2])) > 5) {
    .oba_source_error("numeric_profile_limit", "Exponent work bound exceeded")
  }
  exponent <- if (length(parts) == 2) {
    as.double(parts[2])
  } else {
    0
  }
  if (!is.finite(exponent)) {
    .oba_source_error("numeric_profile_limit", "Unsupported exponent")
  }
  point <- regexpr(".", parts[1], fixed = TRUE)[1]
  scale <- if (point > 0) {
    nchar(parts[1]) - point
  } else {
    0
  }
  digits <- gsub(".", "", parts[1], fixed = TRUE)
  negative <- startsWith(digits, "-")
  digits <- sub("^0+", "", sub("^[+-]", "", digits))
  if (!nzchar(digits)) {
    digits <- "0"
  }
  coefficient <- .oba_source_big(
    paste0(
      if (negative) {
        "-"
      } else {
        ""
      },
      digits
    )
  )
  scale <- scale - exponent
  if (scale < -4096 || nchar(digits) + max(0, -scale) > 4096) {
    .oba_source_error("numeric_profile_limit", "Decimal work bound exceeded")
  }
  if (scale < 0) {
    coefficient <- .oba_source_big_pow10(coefficient, -scale)
    scale <- 0
  }
  .oba_source_num(coefficient, scale)
}

.oba_source_num_text <- function(value) {
  digits <- .oba_source_big_text(.oba_source_big_abs(value$c))
  if (!value$scale) {
    return(.oba_source_big_text(value$c))
  }
  if (nchar(digits) <= value$scale) {
    digits <- paste0(strrep("0", value$scale + 1 - nchar(digits)), digits)
  }
  cut <- nchar(digits) - value$scale
  paste0(
    if (value$c$s < 0) {
      "-"
    } else {
      ""
    },
    substr(digits, 1, cut),
    ".",
    substring(digits, cut + 1)
  )
}

.oba_source_num_add <- function(a, b) {
  scale <- max(a$scale, b$scale)
  .oba_source_num(
    .oba_source_big_add(
      .oba_source_big_pow10(a$c, scale - a$scale),
      .oba_source_big_pow10(
        b$c,
        scale - b$scale

      )
    ),
    scale
  )
}

.oba_source_num_sub <- function(a, b) {
  b$c <- .oba_source_big_neg(b$c)
  .oba_source_num_add(a, b)
}

.oba_source_num_mul <- function(a, b) {
  .oba_source_num(.oba_source_big_mul(a$c, b$c), a$scale + b$scale)
}

.oba_source_num_weight <- function(a) {
  if (!a$c$s) {
    return(c(0, 0))
  }
  digits <- .oba_source_big_text(.oba_source_big_abs(a$c))
  weight <- floor((nchar(digits) - a$scale - 1) / 4)
  shift <- -a$scale - 4 * weight
  first <- if (shift >= 0) {
    .oba_source_big_pow10(.oba_source_big_abs(a$c), shift)
  } else {
    .oba_source_big_divmod(
      .oba_source_big_abs(a$c),
      .oba_source_big_pow10(
        .oba_source_big("1"),
        -shift

      )
    )$q
  }
  c(weight, as.double(.oba_source_big_text(first)))
}

.oba_source_num_div <- function(a, b) {
  if (!b$c$s) {
    .oba_source_error("division_by_zero", "Source numeric division by zero")
  }
  wa <- .oba_source_num_weight(a)
  wb <- .oba_source_num_weight(b)
  weight <- wa[1] - wb[1] - as.double(wa[2] <= wb[2])
  scale <- min(1000, max(16 - 4 * weight, a$scale, b$scale, 0))
  shift <- scale + b$scale - a$scale
  numerator <- a$c
  denominator <- b$c
  if (shift >= 0) {
    numerator <- .oba_source_big_pow10(numerator, shift)
  } else {
    denominator <- .oba_source_big_pow10(denominator, -shift)
  }
  .oba_source_num(.oba_source_big_round(numerator, denominator), scale)
}

.oba_source_num_sqrt <- function(a) {
  if (a$c$s < 0) {
    .oba_source_error("numeric_sqrt_negative", "Negative numeric square root")
  }
  scale <- min(1000, max(16 - (2 * .oba_source_num_weight(a)[1] + 1), a$scale, 0))
  shift <- 2 * scale - a$scale
  numerator <- a$c
  denominator <- .oba_source_big("1")
  if (shift >= 0) {
    numerator <- .oba_source_big_pow10(numerator, shift)
  } else {
    denominator <- .oba_source_big_pow10(denominator, -shift)
  }
  root <- .oba_source_big_sqrt(.oba_source_big_divmod(numerator, denominator)$q)
  twice <- .oba_source_big_add(
    .oba_source_big_mul(root, .oba_source_big("2")),
    .oba_source_big("1")
  )
  right <- .oba_source_big_mul(denominator, .oba_source_big_mul(twice, twice))
  if (
    .oba_source_big_cmp(.oba_source_big_mul(numerator, .oba_source_big("4")), right) >=
      0
  ) {
    root <- .oba_source_big_add(root, .oba_source_big("1"))
  }
  .oba_source_num(root, scale)
}

.oba_source_num_float <- function(value) {
  result <- as.double(.oba_source_num_text(value))
  if (!is.finite(result)) {
    .oba_source_error("float_overflow", "NUMERIC overflows float8")
  }
  if (result == 0 && value$c$s != 0) {
    .oba_source_error("float_underflow", "NUMERIC underflows float8")
  }
  result
}

.oba_source_num_round <- function(value, scale) {
  if (
    !is.numeric(scale) || length(scale) != 1 ||
      !is.finite(scale) || scale != floor(scale) ||
      abs(scale) > 16383
  ) {
    .oba_source_error("invalid_scale", "Unsupported rounding scale")
  }
  if (scale >= value$scale) {
    return(.oba_source_num(.oba_source_big_pow10(value$c, scale - value$scale), scale))
  }
  coefficient <- .oba_source_big_round(
    value$c,
    .oba_source_big_pow10(
      .oba_source_big("1"),
      value$scale - scale

    )
  )
  if (scale < 0) {
    .oba_source_num(.oba_source_big_pow10(coefficient, -scale))
  } else {
    .oba_source_num(coefficient, scale)
  }
}

.oba_source_coefficient_limit <- function() {
  .oba_source_big(paste0(
    "65180997755924829733919647941820746285397925953532483881712956345890554957692345",
    "37913227393372055289865958179294147150859368676040799264843045119284418709320513",
    "45701920497189836853622811823396658854236260809144596161990535150723434393624185",
    "23299791635662314426001635607121701361835268617010709138739323785782959166885185",
    "84413927248514287895640140798254744082419628726834367651186025848992049070223404",
    "87361487389330768841813942493311690950378036441011900151855006012481095085061821",
    "22580464980530387853908809668338616079014477986685477017481081420679112868186340",
    "65705665586776482714110028889062011606388098240777090822964995734605180800050274",
    "36893029024109340117322460960344729666434958561945501476233490928363960560271307",
    "98544850009771681708428225264654568299096089140280005762318025702736462366117121",
    "53105235693520657446689044944727017401939186087278190766797026433834302698166670",
    "04264681273143485831251168110659610327362276138021355201889192371756730808029693",
    "08469400167099723250852648299062276928785734425566555371289061690301535811100425",
    "61576979878618786163435291357296793902198410777347556516069044339530767352272175",
    "74887056278214976225181579121641998103510274411650356764826777448576365158193643",
    "34432439738114139863263466505946350775425985541102787038319284491321790971952125",
    "97405555767400112848498314903643502704324162735489559989062874826527060598766797",
    "92266267545086267458699111962315231773744466255082707391664623653233005145446573",
    "52279472199304946098146861318837000828396142711109111554553544431205965647245240",
    "01380964078670488620853652303584090793930917326612395441216370613137199829569549",
    "32456286500083324514357797910866878893240154306385251303529015121080295230848542",
    "38175744465857816148252419807675665665204541381757880095097760566679005026234836",
    "78447757928229354697701350850777963191208397094594879508194208520152637330027618",
    "29541172577180045060075454092181713905222264458227007816027114990340287183640495",
    "11762074512921254428489721496054489178115857332592373069703006007270911274885585",
    "34750103801718424377853536203725186987513899588073703081687107590063026834711226",
    "06240760009711555622468569086340031277620155868534748589009612304444615045136302",
    "12657380964423099822905189447317573592398783315058542196389420649001932937093416",
    "21275181804292688880346357779825096269776492406466839458668132558787428635022030",
    "62375925689091172903351906584248636221507626504013605092532581139272738424178655",
    "03741968436536091967567811278647280648554680769906869164889463403040573039744646",
    "97869865598147936162594878467430711862076104085741362651083079649059621270122461",
    "92850201008539036140820450889760537735816889503643005148879555404425767333944490",
    "56838310772735448009007484110734821680398334086988714460462066605485544449497203",
    "28370528711538363407350599709654893880841372881906292550613218048909503370100855",
    "42890381184381437735173882021611014967033878242379160240724112688428639656584135",
    "05308791381187990106546248281708213847221837559692196715945396392725986234047334",
    "38063453528439017105136275297167938613297169767184138274337797369396330204170228",
    "38573096892630148105583697326314178141077534166929127112631890830642523750175078",
    "58477147570456188212253602715564428649744487277692052927217973659961536718749058",
    "25830649844078717984297130030669349276234091664144468883097309639331790252733973",
    "76065356372015182295725461613609876181110504665525465816357905965885315040960394",
    "89643840277923270402514676145949994753409394065443544116785772624973511982570630",
    "14088079509077479358267523325815472202479262661928449407876277340145935377104485",
    "91811098200406711577056264824475426887093218500957452482256401775027001746349260",
    "93841867493238159319481531880778096879940064973454513830548998110183199377604420",
    "86834701974239283627292067246491364265677042405832788169248825825495300430555637",
    "37661259141907621890698768166530275367579759732541295577967043853942727387796373",
    "09188947033811008935797710199977814710841073240430737553355139687751950381711040",
    "55755680534811916582697218717447896937428572142242847209056350575527063881236781",
    "84954075529384576631273380955035003165986019352965622731826880678747368253220905",
    "9296848394584063"
  ))
}
