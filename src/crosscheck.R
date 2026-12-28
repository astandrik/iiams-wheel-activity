# Independent check by expanding the two arms to 1,404 equally weighted units.
# Rscript --vanilla src/crosscheck.R [raw_folder] [project_root]
args <- commandArgs(trailingOnly=TRUE)
base <- if (length(args)>=2) args[2] else "."
options(warn=2,stringsAsFactors=FALSE)
readtab <- function(n) read.csv(file.path(base,"results",n),na.strings=c("","NA"),check.names=FALSE)
p <- read.csv(file.path(base,"evidence","panel.csv"),na.strings=c("","NA"))
stopifnot(nrow(p)==186, !anyDuplicated(p$id),sum(p$arm=="tr8")==78,sum(p$arm=="adlib")==108)
starts <- c(585+21*(0:4),711+21*(0:4))
days <- c(700,816)
if (length(args)>=1 && args[1]!="-") {
  # Read the registry and scores independently of the Python extraction.
  reg <- read.csv(file.path(args[1],"mouse_data.csv"),check.names=FALSE)
  h <- read.csv(file.path(args[1],"healthspan_index.csv"),check.names=FALSE)
  ii <- which(reg$Sex=="M" & reg$Feeding %in% c("tr8","adlib"))
  stopifnot(length(ii)==181,nrow(reg)==516,
            all(as.numeric(as.Date(reg$DOD[ii])-as.Date(reg$DOB[ii]))==reg$LifespanDays[ii]))
  keys <- reg$MouseID[ii]; whichrow <- match(paste0("m",keys),p$id)
  stopifnot(all(ii+1==p$row[whichrow]),all(p$day[whichrow]==reg$LifespanDays[ii]),
            all(p$arm[whichrow]==reg$Feeding[ii]))
  nlink <- part <- 0
  for (start in starts) {
    y <- h[h$age_days==start & h$MouseID %in% keys,]
    stopifnot(!anyDuplicated(y$MouseID))
    nlink <- nlink+nrow(y)
    old <- y$wheel_average[match(keys,y$MouseID)]
    exc <- reg$LifespanDays[ii]<start+21
    part <- part+sum(!is.na(old[exc]))
    old[exc] <- NA_real_
    new <- p[[paste0("w",start)]][whichrow]
    stopifnot(identical(is.na(old),is.na(new)),all(old==new,na.rm=TRUE))
  }
  cat("PASS raw registry and wheel scores",length(ii),"rows",nlink,"positions",part,"partial\n")
}
T8 <- subset(p,arm=="tr8"); AL <- subset(p,arm=="adlib")
stopifnot(sum(is.na(T8$day))==1,sum(is.na(AL$day))==4)
# The curve model identifies candidate omissions. These checks are conditional on that model.
stopifnot(setequal(T8$id[T8$free==1],c('m317','m327','m401','m485','gap_tr8_1')),
          setequal(AL$id[AL$free==1 & !is.na(AL$day)],c('m270','m289','m403','m410','m469')))
levels_at <- function(w) round(as.matrix(T8[paste0("w",starts[(1:5)+5*(w-1)])])*1e9)
flag <- function(w,strict=FALSE,epsilon=0) {
  z <- levels_at(w)
  # Integers in quarter nanounits, representable exactly at these magnitudes.
  ref <- 4*z[,1]; mid <- 4*(if (strict) pmax(z[,2],z[,3]) else pmin(z[,2],z[,3]))
  fin <- 4*pmin(z[,4],z[,5])
  s <- round(4e9*epsilon)
  complete.cases(z) & ref-s<=fin+s & mid-s<pmin(ref,fin)+s
}
calc <- function(left,right,mark,cut) {
  i <- c(which(mark)[order(-left[mark])],which(!mark)[order(left[!mark])])
  u <- pmax(0,rep(left[i],each=18)-pmax(cut,rep(sort(right),each=13)))
  m <- rep(mark[i],each=18)
  c(sum(u[m]),sum(u[!m]))
}
X <- pmin(862,ifelse(is.na(T8$day),1,T8$day))
Y <- pmin(862,ifelse(is.na(AL$day),862,AL$day))
Yhigh <- ifelse(AL$free==1,862,Y)
free <- which(T8$free==1)
stopifnot(all(is.na(levels_at(1)[free,])),all(is.na(levels_at(2)[free,])))
tab <- readtab("cases.csv")
for (k in seq_len(nrow(tab))) {
  r <- tab[k,]; w <- match(r$start,days)
  plus <- startsWith(r$case,"both")
  yy <- if (plus) Yhigh else Y
  xx <- X
  fixed <- flag(w,grepl("strict",r$case))
  lab <- fixed
  if (endsWith(r$case,"possible")) {
    xx[if (plus) free else which(is.na(T8$day))] <- 862
    lab <- lab | (T8$free==1 & xx>days[w])
  }
  stopifnot(all(calc(xx,yy,lab,days[w])==c(r$U,r$V)),
            setequal(strsplit(r$ids," ")[[1]],T8$id[fixed]),
            r$complete==sum(complete.cases(levels_at(w))),
            r$Zlower==18*sum(pmax(0,X-days[w]))-13*sum(pmax(0,yy-days[w])))
}
cat("PASS",nrow(tab),"separate sharp upper bounds by expanded quantile matching\n")
cases <- readtab('thresholds.csv')
allsets <- as.matrix(expand.grid(rep(list(c(FALSE,TRUE)),length(free))))
tested <- 0
bound <- function(cas,inc,budget,d,w){
  best <- -Inf
  yy <- if(cas=='both')pmin(Yhigh,Y+d) else Yhigh
  sub <- allsets[rowSums(allsets)<=budget,,drop=FALSE]
  if(cas=='named')sub <- sub[!sub[,which(is.na(T8$day[free]))],,drop=FALSE]
  for (j in seq_len(nrow(sub))) {
    chosen <- free[sub[j,]]
    xx <- X
    xx[free] <- pmin(862,xx[free]+inc*(!is.na(T8$day[free])))
    xx[chosen] <- ifelse(is.na(T8$day[chosen]),862,pmin(862,X[chosen]+d))
    mark <- flag(w) | ((seq_along(X) %in% chosen) & xx>days[w])
    pair <- calc(xx,yy,mark,days[w])
    best <- max(best,pair[1]-pair[2])
  }
  best
}
for (k in seq_len(nrow(cases))) {
  r <- cases[k,]
  for (w in 1:2) {
    d <- r[[paste0("first",days[w])]]
    prev <- r[[paste0("prev",days[w])]]
    check <- function(d) bound(r$policy,r$shift,r$budget,d,w)
    stopifnot(prev==check(if(is.na(d))862 else d-1),prev<r$strict)
    if (!is.na(d))stopifnot(check(d)==r[[paste0("at",days[w])]],check(d)>=r$strict)
    tested <- tested+1
  }
}
cat("PASS",tested,"single-window boundary tests with all allowed subsets at the boundary and predecessor\n")
err <- readtab("error-count.csv")
for(k in seq_len(nrow(err))){
 r <- err[k,];w <- match(r$start,days);lab <- flag(w)
 ii <- which(!lab & X==862 & complete.cases(levels_at(w)))
 lab[head(rev(ii),r$budget)] <- TRUE
 stopifnot(all(calc(X,if(r$clock=='both')Yhigh else Y,lab,days[w])==c(r$U,r$V)))
}
ep <- readtab('perturb.csv')
for(k in seq_len(nrow(ep))){
 r <- ep[k,]
 for(w in 1:2){
   lab <- flag(w,FALSE,r$tested)
   stopifnot(sum(lab)==r[[paste0("marked",w)]])
   stopifnot(all(calc(X,if(r$policy=='both')Yhigh else Y,lab,days[w])==
                   c(r[[paste0("U",w)]],r[[paste0("V",w)]])))
 }
}
cat("PASS",nrow(err),"mark-change tests and",2*nrow(ep),"score-tolerance checks\n")

# Separately derive the most exposure assignable to flexible, unmarked
# records under equality of the upper bounds, using expanded rank plans.
boundtab <- readtab("loss-set.csv")
dips <- flag(1)
slack <- vapply(701:862,function(t)13*sum(Yhigh>=t)-18*sum(X>=t & !dips),numeric(1))
stopifnot(sum(floor(pmax(0,slack)/18))==6, all(which(slack>=18)==1:6))
for (k in 0:7) {
  xx <- X
  if(k>0)xx[which(T8$id=='m485')] <- 700+k
  v <- calc(xx,Yhigh,dips,700)
  if(k<=6) {
    p0 <- sum(v)
    zn <- 18*sum(pmax(0,xx-700))-13*sum(pmax(0,Yhigh-700))
    stopifnot(p0==24899,p0-zn==153-18*k,p0-zn==boundtab$L[k+1])
  }else stopifnot(v[2]>16475)
}
cat("PASS seven loss values, calendar upper limit and first infeasible day\n")

# Check the maximum sensitivity radius over all baseline maximizers.
# The optional third file is a flat rendering of the primal and dual values,
# with no allowed-edge mask. Rebuild that mask from the two studies of tails.
if(length(args)>=3) {
  cert <- read.csv(args[3],na.strings="",check.names=FALSE)
  stopifnot(nrow(unique(cert[c("policy","cut","side")]))==8)
  baseline <- lapply(1:2,flag)
  for(policy in c("recorded","both")) {
    y <- if(policy=="recorded") Y else Yhigh
    bins <- sort(unique(y))
    bmass <- as.numeric(table(y))*13
    permitted <- matrix(TRUE,length(X),length(bins))
    gain <- list()
    for (j in 1:2) {
      gain[[j]] <- pmax(outer(X,pmax(days[j],bins),"-"),0)
      for(t in (days[j]+1):862){
        plus <- X>=t & baseline[[j]]
        minus <- X>=t & !baseline[[j]]
        low <- bins<t
        h <- sum(bmass[!low])
        if(sum(plus)*18<=1404-h)permitted[plus,!low] <- FALSE
        if(sum(plus)*18>=1404-h)permitted[!plus,low] <- FALSE
        if(sum(minus)*18>=h)permitted[!minus,!low] <- FALSE
        if(sum(minus)*18<=h)permitted[minus,low] <- FALSE
      }
    }
    for(j in 1:2)for(side in c("before","after")){
      d <- cert[cert$policy==policy & cert$cut==days[j] & cert$side==side,]
      a <- d[d$kind=="a",]
      b <- d[d$kind=="b",]
      z <- d[d$kind=="p",]
      alpha <- a$value[match(T8$id,a$id)]
      beta <- b$value[match(bins,b$day)]
      plan <- matrix(0,length(X),length(bins))
      plan[cbind(match(z$id,T8$id),match(z$day,bins))] <- z$value
      stopifnot(all(plan>=0),all(plan[!permitted]==0),
                all(rowSums(plan)==18),all(colSums(plan)==bmass))
      for(w in 1:2){
        orig <- gain[[w]]*plan
        bounds <- calc(X,y,baseline[[w]],days[w])
        stopifnot(all(c(sum(orig[baseline[[w]],]),sum(orig[!baseline[[w]],]))==bounds))
      }
      just <- ifelse(as.logical(unique(d$strict)),1,0) - as.integer(side=="before")
      r <- unique(d$radius)+just/4e9
      stopifnot(length(r)==1L)
      cost <- gain[[j]]*flag(j,FALSE,r)
      stopifnot(all(outer(alpha,beta,"+")[permitted]<=cost[permitted]))
      U <- sum(plan*cost)
      P <- sum(plan*gain[[j]])
      stopifnot(U==18*sum(alpha)+sum(bmass*beta))
      stopifnot(if(side=="before") 2*U<P else 2*U>P)
      cat("PASS all-pairing extremum",policy,days[j],side,sprintf("%.10f",unique(d$radius)),2*U-P,"\n")
    }
  }
}


# Independent check for unknown identities by sorted unit comparisons
# and a direct sum of the two feasible witnesses. No need to trust an optimizer.
if(length(args)>=4){
  plans <- read.csv(args[4],check.names=FALSE)
  early <- flag(1)
  late <- flag(2)
  stopifnot(!any(early&late),all(X[late]>816))
  x9 <- ifelse(early,pmax(816,X),X)
  for(k in 9:11){
    yy <- Y
    yy[order(Y)[1:k]] <- 862
    if(k==9) {
      stopifnot(all(calc(x9,yy,early,700)==c(9414,9933)),
                all(calc(x9,yy,late,816)==c(3834,3786)))
      next
    }
    xx <- X
    if(k==10){
      stopifnot(all(calc(X,yy,early,700)==c(8424,8540)),
                8424+6*18<8540,8424+7*18>8540)
      xx[T8$id=="m415"] <- 776
    }
    z <- plans[plans$k==k,]
    ids <- match(z$id,T8$id)
    stopifnot(all(z$units>0),all(tapply(z$units,ids,sum)==18),
              all(sort(rep(z$day,z$units))==rep(sort(yy),each=13)))
    for(j in 1:2){
      gains <- z$units*pmax(0,xx[ids]-pmax(days[j],z$day))
      mark <- flag(j)[ids]
      stopifnot(sum(gains[mark])>sum(gains[!mark]))
      cat("PASS unknown IDs",k,days[j],sum(gains[mark]),sum(gains[!mark]),"\n")
    }
  }
}
